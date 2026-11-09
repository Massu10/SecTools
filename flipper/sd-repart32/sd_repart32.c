/*
 * SD Repart 32
 *
 * Testa a capacidade real do cartao SD (pega cartao falsificado) e cria uma
 * particao FAT32 de ate 32 GiB direto pelo Flipper, sem leitor no PC.
 *
 * Etapas:
 *   1. desmonta o SD;
 *   2. grava marcadores unicos espalhados pelo cartao e le tudo de volta.
 *      Cartao falso "da a volta" (o setor devolve o marcador de outro
 *      endereco) ou devolve lixo depois da capacidade real;
 *   3. se o teste 1 achou falhas, confirma so a regiao que vai virar particao;
 *   4. grava MBR + FAT32 (clusters de 32 KiB, dados alinhados em 4 MiB);
 *   5. remonta o SD e salva um relatorio em /ext/sd_repart32.txt.
 *
 * Tudo no cartao e apagado. O firmware do Flipper nao e alterado.
 */

#include <furi.h>
#include <furi_hal.h>
#include <furi_hal_sd.h>
#include <gui/gui.h>
#include <input/input.h>
#include <power/power_service/power.h>
#include <storage/storage.h>

#include <stdarg.h>
#include <stdio.h>
#include <string.h>

#define TAG "SdRepart32"

#define SECTOR      512u
#define WORDS       (SECTOR / 4u)
#define GRID_DENSE  32768u /* 16 MiB entre marcadores ate o fim do alvo */
#define GRID_SPARSE 131072u /* 64 MiB entre marcadores no resto do cartao */
#define PART_START  8192u /* a particao comeca em 4 MiB */
#define DATA_ALIGN       8192u /* area de dados alinhada em 4 MiB */
#define TARGET_END  67108864u /* 32 GiB em setores: fim maximo da particao */
#define MIN_END     2097152u /* 1 GiB: menos que isso nao vale a pena */
#define ZBUF_SECT   32u /* 16 KiB por gravacao em bloco */
#define SMALL_END   131072u /* modo pequeno: testa setor por setor os primeiros 64 MiB */
#define SMALL_START 2048u /* modo pequeno: particao em 1 MiB, alinhada em 1 MiB */
#define MAGIC0      0x32524453u
#define MAGIC1      0x42525033u
#define REPORT_PATH EXT_PATH("sd_repart32.txt")

typedef struct {
    FuriMutex* mutex;
    char title[24];
    char line[4][28];
    int progress; /* -1 = sem barra */
} Ui;

typedef struct {
    Ui ui;
    Gui* gui;
    ViewPort* view_port;
    FuriMessageQueue* input;
    Storage* storage;
    uint32_t* wbuf; /* 1 setor */
    uint32_t* rbuf; /* 1 setor */
    uint32_t* zbuf; /* ZBUF_SECT setores */
    FuriString* report;
} App;

/* Posicoes testadas: grade densa ate o alvo, esparsa depois, mais o ultimo setor. */
typedef struct {
    uint32_t end;
    uint32_t n_dense;
    uint32_t sparse_start;
    uint32_t n_sparse;
    bool extra;
    uint32_t total;
} Grid;

typedef struct {
    uint32_t total;
    uint32_t ok;
    uint32_t alias; /* setor devolveu o marcador de outro endereco */
    uint32_t bad; /* lixo, zeros ou erro de leitura */
    uint32_t write_errors;
    uint32_t alias_gcd; /* mdc das distancias de alias = tamanho real provavel */
    uint32_t first_bad;
    uint32_t first_alias;
} Probe;

typedef struct {
    uint32_t start; /* LBA do inicio da particao */
    uint32_t size; /* setores da particao */
    uint32_t rsvd; /* setores reservados */
    uint32_t fat; /* setores por FAT */
    uint32_t spc; /* setores por cluster */
    uint32_t clusters;
    uint32_t data; /* LBA do cluster 2 (pasta raiz) */
} Fat32;

/* ------------------------------------------------------------------ util */

static inline uint32_t min_u32(uint32_t a, uint32_t b) {
    return a < b ? a : b;
}

static inline uint32_t align_down(uint32_t v, uint32_t a) {
    return v - (v % a);
}

static inline uint32_t mib(uint32_t sectors) {
    return sectors / 2048u;
}

static uint32_t gcd32(uint32_t a, uint32_t b) {
    while(b) {
        uint32_t t = a % b;
        a = b;
        b = t;
    }
    return a;
}

static void put16(uint8_t* p, uint16_t v) {
    p[0] = (uint8_t)v;
    p[1] = (uint8_t)(v >> 8);
}

static void put32(uint8_t* p, uint32_t v) {
    p[0] = (uint8_t)v;
    p[1] = (uint8_t)(v >> 8);
    p[2] = (uint8_t)(v >> 16);
    p[3] = (uint8_t)(v >> 24);
}

/* Deixa as tarefas de prioridade baixa rodarem durante lacos longos. */
static inline void breathe(uint32_t i) {
    if((i & 7u) == 0) furi_delay_tick(1);
}

/* "47 MiB" ou "31.9 GiB" a partir de setores */
static void fmt_size(char* out, size_t size, uint32_t sectors) {
    uint32_t m = mib(sectors);
    if(m < 1024u) {
        snprintf(out, size, "%lu MiB", m);
    } else {
        snprintf(out, size, "%lu.%lu GiB", m / 1024u, (m % 1024u) * 10u / 1024u);
    }
}

/* -------------------------------------------------------------------- UI */

static void draw_cb(Canvas* canvas, void* ctx) {
    App* app = ctx;
    furi_mutex_acquire(app->ui.mutex, FuriWaitForever);
    canvas_clear(canvas);
    canvas_set_font(canvas, FontPrimary);
    canvas_draw_str(canvas, 2, 10, app->ui.title);
    canvas_set_font(canvas, FontSecondary);
    for(int i = 0; i < 4; i++) {
        canvas_draw_str(canvas, 2, 21 + i * 10, app->ui.line[i]);
    }
    if(app->ui.progress >= 0) {
        canvas_draw_frame(canvas, 2, 56, 124, 7);
        canvas_draw_box(canvas, 4, 58, (120 * app->ui.progress) / 100, 3);
    }
    furi_mutex_release(app->ui.mutex);
}

static void input_cb(InputEvent* event, void* ctx) {
    App* app = ctx;
    furi_message_queue_put(app->input, event, 0);
}

static void ui_show(
    App* app,
    const char* title,
    const char* l0,
    const char* l1,
    const char* l2,
    const char* l3,
    int progress) {
    const char* lines[4] = {l0, l1, l2, l3};
    furi_mutex_acquire(app->ui.mutex, FuriWaitForever);
    if(title) strlcpy(app->ui.title, title, sizeof(app->ui.title));
    for(size_t i = 0; i < 4; i++) {
        strlcpy(app->ui.line[i], lines[i] ? lines[i] : "", sizeof(app->ui.line[i]));
    }
    app->ui.progress = progress;
    furi_mutex_release(app->ui.mutex);
    view_port_update(app->view_port);
}

/* Troca so a primeira linha e a barra. */
static void ui_progress(App* app, const char* l0, int progress) {
    furi_mutex_acquire(app->ui.mutex, FuriWaitForever);
    if(l0) strlcpy(app->ui.line[0], l0, sizeof(app->ui.line[0]));
    app->ui.progress = progress;
    furi_mutex_release(app->ui.mutex);
    view_port_update(app->view_port);
}

/* Espera OK (do tipo pedido) ou Back. true = OK. */
static bool wait_ok(App* app, InputType ok_type) {
    InputEvent ev;
    furi_message_queue_reset(app->input);
    while(true) {
        if(furi_message_queue_get(app->input, &ev, FuriWaitForever) != FuriStatusOk) continue;
        if(ev.key == InputKeyBack && ev.type == InputTypeShort) return false;
        if(ev.key == InputKeyOk && ev.type == ok_type) return true;
    }
}

__attribute__((format(printf, 2, 3))) static void report(App* app, const char* fmt, ...) {
    va_list args;
    va_start(args, fmt);
    FuriString* line = furi_string_alloc_vprintf(fmt, args);
    va_end(args);
    FURI_LOG_I(TAG, "%s", furi_string_get_cstr(line));
    furi_string_cat(app->report, line);
    furi_string_cat(app->report, "\n");
    furi_string_free(line);
}

/* ------------------------------------------------------------- SD bruto */

static bool put_sector(uint32_t lba, const uint32_t* buf) {
    return furi_hal_sd_write_blocks(buf, lba, 1) == FuriStatusOk;
}

static bool sd_zero(App* app, uint32_t lba, uint32_t count) {
    memset(app->zbuf, 0, ZBUF_SECT * SECTOR);
    for(uint32_t i = 0; count; i++) {
        uint32_t n = min_u32(count, ZBUF_SECT);
        if(furi_hal_sd_write_blocks(app->zbuf, lba, n) != FuriStatusOk) {
            FURI_LOG_E(TAG, "erro zerando LBA %lu", lba);
            return false;
        }
        lba += n;
        count -= n;
        breathe(i);
    }
    return true;
}

/* Le 2 setores e compara o primeiro: leitura de 1 setor pode vir do cache do firmware. */
static bool check_sector(App* app, uint32_t lba, const uint8_t* expect) {
    if(furi_hal_sd_read_blocks(app->zbuf, lba, 2) != FuriStatusOk) return false;
    return memcmp(app->zbuf, expect, SECTOR) == 0;
}

/* ------------------------------------------------- teste de capacidade */

static void marker_fill(uint32_t* b, uint32_t lba, uint32_t nonce) {
    b[0] = MAGIC0;
    b[1] = MAGIC1;
    b[2] = lba;
    b[3] = nonce;
    uint32_t x = lba ^ nonce ^ 0x9E3779B9u;
    if(x == 0) x = 0xA5A5A5A5u;
    for(size_t i = 4; i < WORDS; i++) {
        x ^= x << 13;
        x ^= x >> 17;
        x ^= x << 5;
        b[i] = x;
    }
}

static void grid_init(Grid* g, uint32_t dense_end, uint32_t end) {
    if(dense_end > end) dense_end = end;
    g->end = end;
    g->n_dense = (dense_end + GRID_DENSE - 1) / GRID_DENSE;
    g->sparse_start = ((dense_end + GRID_SPARSE - 1) / GRID_SPARSE) * GRID_SPARSE;
    g->n_sparse = end > g->sparse_start ?
                      (end - g->sparse_start + GRID_SPARSE - 1) / GRID_SPARSE :
                      0;
    uint32_t last = 0;
    if(g->n_sparse) {
        last = g->sparse_start + (g->n_sparse - 1) * GRID_SPARSE;
    } else if(g->n_dense) {
        last = (g->n_dense - 1) * GRID_DENSE;
    }
    g->extra = (end - 1) != last;
    g->total = g->n_dense + g->n_sparse + (g->extra ? 1 : 0);
}

static uint32_t grid_pos(const Grid* g, uint32_t i) {
    if(i < g->n_dense) return i * GRID_DENSE;
    i -= g->n_dense;
    if(i < g->n_sparse) return g->sparse_start + i * GRID_SPARSE;
    return g->end - 1;
}

/* Zera os primeiros 64 MiB, menos os marcadores. Empurra o cache interno do
 * cartao e apaga o que um cartao falso tenha jogado aqui fora da grade,
 * o que transforma esse caso em leitura errada (detectavel). */
static bool zero_gaps(App* app, uint32_t limit, int p_from, int p_to) {
    uint32_t end = min_u32(limit, GRID_SPARSE);
    uint32_t steps = (end + GRID_DENSE - 1) / GRID_DENSE;
    for(uint32_t k = 0; k < steps; k++) {
        uint32_t from = k * GRID_DENSE + 1;
        uint32_t to = min_u32((k + 1) * GRID_DENSE, end);
        if(to > from && !sd_zero(app, from, to - from)) return false;
        ui_progress(
            app,
            "Limpando cache...",
            p_from + (int)(((uint32_t)(p_to - p_from) * (k + 1)) / steps));
    }
    return true;
}

/* Se o setor lido e o marcador de OUTRO endereco, devolve esse endereco. */
static bool
    alias_source(App* app, const uint32_t* b, uint32_t lba, uint32_t nonce, uint32_t* other) {
    if(b[0] != MAGIC0 || b[1] != MAGIC1 || b[3] != nonce || b[2] == lba) return false;
    uint32_t src = b[2];
    marker_fill(app->wbuf, src, nonce);
    if(memcmp(b, app->wbuf, SECTOR) != 0) return false;
    *other = src;
    return true;
}

/* Confere um setor lido contra o marcador esperado e soma no resultado. */
static void classify(
    App* app,
    Probe* r,
    const uint32_t* got,
    bool read_ok,
    uint32_t lba,
    uint32_t nonce) {
    uint32_t other = 0;
    marker_fill(app->wbuf, lba, nonce);
    if(read_ok && memcmp(got, app->wbuf, SECTOR) == 0) {
        r->ok++;
    } else if(read_ok && alias_source(app, got, lba, nonce, &other)) {
        uint32_t d = other > lba ? other - lba : lba - other;
        r->alias_gcd = gcd32(r->alias_gcd, d);
        r->alias++;
        if(lba < r->first_alias) r->first_alias = lba;
        if(r->alias <= 4) {
            FURI_LOG_W(TAG, "alias: LBA %lu devolveu o marcador do LBA %lu", lba, other);
        }
    } else {
        r->bad++;
        if(lba < r->first_bad) r->first_bad = lba;
        if(r->bad <= 4) {
            FURI_LOG_W(
                TAG, "falha: LBA %lu (%s)", lba, read_ok ? "dado errado" : "erro de leitura");
        }
    }
}

static void probe_run(App* app, const Grid* g, uint32_t nonce, Probe* r, const char* title) {
    char text[28];
    memset(r, 0, sizeof(*r));
    r->total = g->total;
    r->first_bad = UINT32_MAX;
    r->first_alias = UINT32_MAX;
    ui_show(app, title, "Gravando...", "Nao desligue nem", "tire o cartao!", NULL, 0);

    /* 1) um marcador unico em cada posicao */
    for(uint32_t i = 0; i < g->total; i++) {
        uint32_t lba = grid_pos(g, i);
        marker_fill(app->wbuf, lba, nonce);
        if(!put_sector(lba, app->wbuf)) r->write_errors++;
        if((i & 63u) == 0) {
            snprintf(text, sizeof(text), "Gravando %lu/%lu", i, g->total);
            ui_progress(app, text, (int)((i * 40u) / g->total));
        }
        breathe(i);
    }

    /* 2) limpa as lacunas dos primeiros 64 MiB */
    if(!zero_gaps(app, g->end, 40, 60)) r->write_errors++;

    /* 3) le tudo de volta e classifica */
    for(uint32_t i = 0; i < g->total; i++) {
        uint32_t lba = grid_pos(g, i);
        bool read_ok = furi_hal_sd_read_blocks(app->rbuf, lba, 1) == FuriStatusOk;
        classify(app, r, app->rbuf, read_ok, lba, nonce);
        if((i & 63u) == 0) {
            snprintf(text, sizeof(text), "Conferindo %lu/%lu", i, g->total);
            ui_progress(app, text, 60 + (int)((i * 40u) / g->total));
        }
        breathe(i);
    }
    ui_progress(app, "Conferido.", 100);
}

/* Modo pequeno: grava um marcador em TODOS os setores de [0, end) e le de volta.
 * Leituras de 32 setores nao passam pelo cache de 1 setor do firmware. */
static void full_run(App* app, uint32_t end, uint32_t nonce, Probe* r, const char* title) {
    char text[28];
    memset(r, 0, sizeof(*r));
    r->total = end;
    r->first_bad = UINT32_MAX;
    r->first_alias = UINT32_MAX;
    ui_show(app, title, "Gravando...", "Nao desligue nem", "tire o cartao!", NULL, 0);

    uint32_t i = 0;
    for(uint32_t lba = 0; lba < end; lba += ZBUF_SECT, i++) {
        uint32_t n = min_u32(ZBUF_SECT, end - lba);
        for(uint32_t k = 0; k < n; k++) {
            marker_fill(app->zbuf + k * WORDS, lba + k, nonce);
        }
        if(furi_hal_sd_write_blocks(app->zbuf, lba, n) != FuriStatusOk) r->write_errors++;
        if((i & 31u) == 0) {
            snprintf(text, sizeof(text), "Gravando %lu MiB", mib(lba));
            ui_progress(app, text, (int)((lba * 50u) / end));
        }
        breathe(i);
    }

    i = 0;
    for(uint32_t lba = 0; lba < end; lba += ZBUF_SECT, i++) {
        uint32_t n = min_u32(ZBUF_SECT, end - lba);
        bool read_ok = furi_hal_sd_read_blocks(app->zbuf, lba, n) == FuriStatusOk;
        for(uint32_t k = 0; k < n; k++) {
            classify(app, r, app->zbuf + k * WORDS, read_ok, lba + k, nonce);
        }
        if((i & 31u) == 0) {
            snprintf(text, sizeof(text), "Conferindo %lu MiB", mib(lba));
            ui_progress(app, text, 50 + (int)((lba * 50u) / end));
        }
        breathe(i);
    }
    ui_progress(app, "Conferido.", 100);
}

/* Fim exato (setor a setor) do que o teste completo indica ser memoria real. */
static uint32_t full_real_end(const Probe* r, uint32_t end) {
    uint32_t real = end;
    if(r->alias && r->alias_gcd && r->alias_gcd < real) real = r->alias_gcd;
    if(r->bad && r->first_bad < real) real = r->first_bad;
    return real;
}

/* Fim (exclusivo, em setores) do que os marcadores indicam ser memoria real. */
static uint32_t probe_real_end(const Probe* r, uint32_t end) {
    uint32_t real = end;
    if(r->alias && r->alias_gcd && r->alias_gcd < real) real = r->alias_gcd;
    if(r->bad) {
        /* o ultimo ponto bom fica um passo da grade antes do primeiro ruim */
        uint32_t b = r->first_bad >= GRID_DENSE ? r->first_bad - GRID_DENSE + 1 : 0;
        if(b < real) real = b;
    }
    return real;
}

static void probe_report(App* app, const char* name, const Probe* r) {
    report(
        app,
        "%s: %lu marcadores, %lu ok, %lu alias, %lu ruins, %lu erros de gravacao",
        name,
        r->total,
        r->ok,
        r->alias,
        r->bad,
        r->write_errors);
    if(r->alias) {
        report(
            app,
            "  alias: menor vitima LBA %lu, distancia (mdc) %lu setores = %lu MiB",
            r->first_alias,
            r->alias_gcd,
            mib(r->alias_gcd));
    }
    if(r->bad) {
        report(app, "  primeiro setor ruim: LBA %lu (%lu MiB)", r->first_bad, mib(r->first_bad));
    }
}

/* ---------------------------------------------------------------- FAT32 */

static bool fat32_plan(Fat32* f, uint32_t start, uint32_t size, uint32_t align) {
    for(uint32_t spc = 64; spc >= 1; spc >>= 1) {
        uint32_t rsvd = 32;
        uint32_t upper = (size - rsvd) / spc;
        uint32_t fat = ((upper + 2) * 4 + SECTOR - 1) / SECTOR;
        uint32_t data = start + rsvd + 2 * fat;
        rsvd += (align - (data % align)) % align;
        if(rsvd > 0xFFFFu || size <= rsvd + 2 * fat) continue;
        uint32_t clusters = (size - rsvd - 2 * fat) / spc;
        /* FatFs so trata como FAT32 acima de 65525 clusters */
        if(clusters <= 65525u || clusters >= 0x0FFFFFF5u) continue;
        f->start = start;
        f->size = size;
        f->rsvd = rsvd;
        f->fat = fat;
        f->spc = spc;
        f->clusters = clusters;
        f->data = start + rsvd + 2 * fat;
        return true;
    }
    return false;
}

static void lba_to_chs(uint32_t lba, uint8_t* chs) {
    const uint32_t heads = 255, spt = 63;
    uint32_t c = lba / (heads * spt);
    if(c > 1023) {
        chs[0] = 0xFE;
        chs[1] = 0xFF;
        chs[2] = 0xFF;
        return;
    }
    uint32_t h = (lba / spt) % heads;
    uint32_t s = (lba % spt) + 1;
    chs[0] = (uint8_t)h;
    chs[1] = (uint8_t)(((c >> 2) & 0xC0) | (s & 0x3F));
    chs[2] = (uint8_t)(c & 0xFF);
}

static void build_mbr(uint8_t* s, const Fat32* f, uint32_t disk_sig) {
    memset(s, 0, SECTOR);
    put32(s + 0x1B8, disk_sig);
    uint8_t* e = s + 0x1BE;
    e[0] = 0x00;
    lba_to_chs(f->start, e + 1);
    e[4] = 0x0C; /* FAT32 com LBA */
    lba_to_chs(f->start + f->size - 1, e + 5);
    put32(e + 8, f->start);
    put32(e + 12, f->size);
    s[510] = 0x55;
    s[511] = 0xAA;
}

static void build_vbr(uint8_t* s, const Fat32* f, uint32_t vol_id) {
    memset(s, 0, SECTOR);
    s[0] = 0xEB;
    s[1] = 0x58;
    s[2] = 0x90;
    memcpy(s + 3, "MSWIN4.1", 8);
    put16(s + 0x0B, SECTOR);
    s[0x0D] = (uint8_t)f->spc;
    put16(s + 0x0E, (uint16_t)f->rsvd);
    s[0x10] = 2; /* numero de FATs */
    s[0x15] = 0xF8; /* midia fixa */
    put16(s + 0x18, 63);
    put16(s + 0x1A, 255);
    put32(s + 0x1C, f->start); /* setores ocultos */
    put32(s + 0x20, f->size);
    put32(s + 0x24, f->fat);
    put32(s + 0x2C, 2); /* cluster da raiz */
    put16(s + 0x30, 1); /* FSInfo */
    put16(s + 0x32, 6); /* copia do boot */
    s[0x40] = 0x80;
    s[0x42] = 0x29;
    put32(s + 0x43, vol_id);
    memcpy(s + 0x47, "FLIPPER SD ", 11);
    memcpy(s + 0x52, "FAT32   ", 8);
    s[0x5A] = 0xF4; /* hlt; jmp: nao inicializavel */
    s[0x5B] = 0xEB;
    s[0x5C] = 0xFD;
    s[510] = 0x55;
    s[511] = 0xAA;
}

static void build_fsinfo(uint8_t* s, uint32_t free_clusters) {
    memset(s, 0, SECTOR);
    put32(s + 0, 0x41615252u);
    put32(s + 484, 0x61417272u);
    put32(s + 488, free_clusters);
    put32(s + 492, 3); /* proximo cluster livre */
    put32(s + 508, 0xAA550000u);
}

static void build_fat0(uint8_t* s) {
    memset(s, 0, SECTOR);
    put32(s + 0, 0x0FFFFFF8u);
    put32(s + 4, 0x0FFFFFFFu);
    put32(s + 8, 0x0FFFFFFFu); /* cluster 2 = raiz, fim de cadeia */
}

static void build_root(uint8_t* s) {
    memset(s, 0, SECTOR);
    memcpy(s, "FLIPPER SD ", 11);
    s[11] = 0x08; /* rotulo do volume */
}

static bool fat32_write(App* app, const Fat32* f, uint32_t vol_id, uint32_t disk_sig) {
    uint8_t* s = (uint8_t*)app->wbuf;

    ui_progress(app, "Limpando inicio...", 5);
    if(!sd_zero(app, 0, f->start)) return false;

    ui_progress(app, "Area reservada...", 20);
    if(!sd_zero(app, f->start, f->rsvd)) return false;
    build_vbr(s, f, vol_id);
    if(!put_sector(f->start, app->wbuf) || !put_sector(f->start + 6, app->wbuf)) return false;
    build_fsinfo(s, f->clusters - 1);
    if(!put_sector(f->start + 1, app->wbuf) || !put_sector(f->start + 7, app->wbuf)) return false;

    for(uint32_t n = 0; n < 2; n++) {
        ui_progress(app, n ? "FAT 2/2..." : "FAT 1/2...", n ? 65 : 40);
        uint32_t base = f->start + f->rsvd + n * f->fat;
        if(!sd_zero(app, base + 1, f->fat - 1)) return false;
        build_fat0(s);
        if(!put_sector(base, app->wbuf)) return false;
    }

    ui_progress(app, "Pasta raiz...", 90);
    if(!sd_zero(app, f->data + 1, f->spc - 1)) return false;
    build_root(s);
    if(!put_sector(f->data, app->wbuf)) return false;

    /* a tabela de particoes vai por ultimo */
    ui_progress(app, "Tabela (MBR)...", 95);
    build_mbr(s, f, disk_sig);
    return put_sector(0, app->wbuf);
}

static bool fat32_verify(App* app, const Fat32* f, uint32_t vol_id, uint32_t disk_sig) {
    uint8_t* s = (uint8_t*)app->wbuf;
    build_mbr(s, f, disk_sig);
    if(!check_sector(app, 0, s)) return false;
    build_vbr(s, f, vol_id);
    if(!check_sector(app, f->start, s) || !check_sector(app, f->start + 6, s)) return false;
    build_fsinfo(s, f->clusters - 1);
    if(!check_sector(app, f->start + 1, s)) return false;
    build_fat0(s);
    if(!check_sector(app, f->start + f->rsvd, s)) return false;
    if(!check_sector(app, f->start + f->rsvd + f->fat, s)) return false;
    build_root(s);
    return check_sector(app, f->data, s);
}

/* ------------------------------------------------------------ fluxo */

static bool report_save(App* app) {
    bool ok = false;
    size_t len = furi_string_size(app->report);
    File* file = storage_file_alloc(app->storage);
    if(storage_file_open(file, REPORT_PATH, FSAM_WRITE, FSOM_CREATE_ALWAYS)) {
        ok = storage_file_write(file, furi_string_get_cstr(app->report), len) == len;
    }
    storage_file_close(file);
    if(ok) {
        ok = storage_file_open(file, REPORT_PATH, FSAM_READ, FSOM_OPEN_EXISTING) &&
             storage_file_size(file) == len;
        storage_file_close(file);
    }
    storage_file_free(file);
    return ok;
}

static void show_fail(App* app, const char* l0, const char* l1) {
    report(app, "FALHA: %s %s", l0, l1 ? l1 : "");
    ui_show(app, "Erro", l0, l1, "Log: CLI 'log'", "OK=reinicia Back=sai", -1);
}

/* Faz tudo. Retorna true quando o cartao terminou formatado e montado. */
static bool run(App* app) {
    char a[28], b[28], c[16];
    uint32_t t0 = furi_get_tick();

    ui_show(app, "Preparando", "Desmontando o SD...", NULL, NULL, NULL, -1);
    FS_Error err = storage_sd_unmount(app->storage);
    if(err != FSE_OK && err != FSE_NOT_READY) {
        report(app, "Desmontar: %s", filesystem_api_error_get_desc(err));
        show_fail(app, "SD em uso, nao", "desmontou.");
        return false;
    }
    report(app, "SD desmontado (%s)", filesystem_api_error_get_desc(err));

    if(furi_hal_sd_get_card_state() != FuriStatusOk && furi_hal_sd_init(false) != FuriStatusOk) {
        show_fail(app, "Cartao nao", "responde.");
        return false;
    }
    FuriHalSdInfo info;
    if(furi_hal_sd_info(&info) != FuriStatusOk || info.logical_block_size != SECTOR ||
       info.logical_block_count < MIN_END) {
        show_fail(app, "Nao li o tamanho", "do cartao.");
        return false;
    }
    uint32_t n = info.logical_block_count;
    report(
        app,
        "Cartao: %lu setores (%lu MiB), fabricante %02X '%s' '%s' v%u.%u, serie %08lX, %u/%u",
        n,
        mib(n),
        info.manufacturer_id,
        info.oem_id,
        info.product_name,
        info.product_revision_major,
        info.product_revision_minor,
        info.product_serial_number,
        info.manufacturing_month,
        info.manufacturing_year);

    /* Teste 1: o cartao inteiro */
    Grid g;
    grid_init(&g, min_u32(n, TARGET_END), n);
    Probe p1;
    probe_run(app, &g, furi_hal_random_get(), &p1, "Teste 1/2");
    probe_report(app, "Teste 1", &p1);

    /* num cartao bom, setor com dado errado ou de outro endereco nao acontece */
    bool genuine = p1.ok == p1.total;
    bool fake = !genuine;
    uint32_t real_end = genuine ? n : probe_real_end(&p1, n);
    uint32_t s_end = align_down(min_u32(real_end, TARGET_END), DATA_ALIGN);
    report(
        app,
        "Capacidade real estimada: %lu MiB; fim da particao: %lu MiB",
        mib(real_end),
        mib(s_end));

    /* Teste 2: so a regiao que vai virar particao (quando o teste 1 falhou) */
    bool small = false;
    if(!genuine) {
        bool verified = false;
        for(int attempt = 0; attempt < 3 && s_end >= MIN_END; attempt++) {
            Grid g2;
            grid_init(&g2, s_end, s_end);
            Probe p2;
            probe_run(app, &g2, furi_hal_random_get(), &p2, "Teste 2/2");
            probe_report(app, "Teste 2", &p2);
            if(p2.ok == p2.total) {
                verified = true;
                break;
            }
            uint32_t next = align_down(probe_real_end(&p2, s_end), DATA_ALIGN);
            s_end = next < s_end ? next : s_end - DATA_ALIGN;
        }
        if(!verified || s_end < MIN_END) small = true;
    }

    /* Modo pequeno: sem 1 GiB confiavel, testa setor por setor o comeco do cartao */
    uint32_t part_start = PART_START;
    uint32_t align = DATA_ALIGN;
    if(small) {
        uint32_t end1 = min_u32(n, SMALL_END);
        Probe f1;
        full_run(app, end1, furi_hal_random_get(), &f1, "Teste fino 1/2");
        probe_report(app, "Teste fino 1", &f1);
        real_end = full_real_end(&f1, end1);
        s_end = align_down(real_end, SMALL_START);
        report(app, "Modo pequeno: %lu MiB confiaveis no comeco", mib(s_end));
        bool ok2 = false;
        if(s_end > SMALL_START) {
            Probe f2;
            full_run(app, s_end, furi_hal_random_get(), &f2, "Teste fino 2/2");
            probe_report(app, "Teste fino 2", &f2);
            ok2 = f2.ok == f2.total;
        }
        if(!ok2) {
            show_fail(app, "Nem o comeco do", "cartao e confiavel.");
            return false;
        }
        part_start = SMALL_START;
        align = SMALL_START;
    }

    /* Formatacao */
    Fat32 f;
    bool planned = fat32_plan(&f, part_start, s_end - part_start, align) ||
                   (small && fat32_plan(&f, part_start, s_end - part_start, 1));
    if(!planned) {
        show_fail(app, "Pequeno demais", "para FAT32.");
        return false;
    }
    report(
        app,
        "FAT32: inicio LBA %lu, %lu setores, cluster %lu B, %lu clusters, FAT %lu setores, reservados %lu",
        f.start,
        f.size,
        f.spc * SECTOR,
        f.clusters,
        f.fat,
        f.rsvd);
    uint32_t vol_id = furi_hal_random_get();
    uint32_t disk_sig = furi_hal_random_get();
    ui_show(app, "Formatando FAT32", "Comecando...", "Nao desligue nem", "tire o cartao!", NULL, 0);
    if(!fat32_write(app, &f, vol_id, disk_sig)) {
        show_fail(app, "Erro gravando", "a FAT32.");
        return false;
    }
    if(!fat32_verify(app, &f, vol_id, disk_sig)) {
        show_fail(app, "A FAT32 gravada", "nao confere.");
        return false;
    }
    report(app, "FAT32 gravada e conferida");

    /* Remonta e testa um arquivo de verdade */
    ui_show(app, "Montando", "Montando o SD...", NULL, NULL, NULL, -1);
    err = storage_sd_mount(app->storage);
    SDInfo si;
    memset(&si, 0, sizeof(si));
    FS_Error ierr = storage_sd_info(app->storage, &si);
    report(
        app,
        "Montagem: %s; info: %s; tipo %d; total %lu KiB; livre %lu KiB",
        filesystem_api_error_get_desc(err),
        filesystem_api_error_get_desc(ierr),
        (int)si.fs_type,
        si.kb_total,
        si.kb_free);
    bool mounted = err == FSE_OK && ierr == FSE_OK && si.fs_type == FST_FAT32;

    report(app, "Tempo total: %lu s", (furi_get_tick() - t0) / 1000u);
    report(
        app,
        "Resultado: %s",
        fake ? "CARTAO FALSO - a capacidade anunciada e maior que a real" :
               "cartao passou no teste de capacidade");
    bool saved = mounted && report_save(app);
    const char* file_line = saved ? "Arquivo teste: OK" : "Arquivo teste: FALHOU";

    fmt_size(c, sizeof(c), f.size);
    snprintf(b, sizeof(b), "FAT32: %s", c);
    if(!mounted) {
        ui_show(app, "Quase", b, "mas nao montou.", "Reinicie o Flipper", "OK=reinicia Back=sai", -1);
    } else if(fake) {
        fmt_size(c, sizeof(c), real_end);
        snprintf(a, sizeof(a), "Real ~%s", c);
        ui_show(app, "Cartao FALSO", a, b, file_line, "OK=reinicia Back=sai", -1);
    } else {
        ui_show(app, "Pronto!", "Teste do SD: OK", b, file_line, "OK=reinicia Back=sai", -1);
    }
    return mounted;
}

static App* app_alloc(void) {
    App* app = malloc(sizeof(App));
    memset(app, 0, sizeof(App));
    app->ui.mutex = furi_mutex_alloc(FuriMutexTypeNormal);
    app->ui.progress = -1;
    app->input = furi_message_queue_alloc(8, sizeof(InputEvent));
    app->view_port = view_port_alloc();
    view_port_draw_callback_set(app->view_port, draw_cb, app);
    view_port_input_callback_set(app->view_port, input_cb, app);
    app->gui = furi_record_open(RECORD_GUI);
    gui_add_view_port(app->gui, app->view_port, GuiLayerFullscreen);
    app->storage = furi_record_open(RECORD_STORAGE);
    app->wbuf = malloc(SECTOR);
    app->rbuf = malloc(SECTOR);
    app->zbuf = malloc(ZBUF_SECT * SECTOR);
    app->report = furi_string_alloc();
    return app;
}

static void app_free(App* app) {
    view_port_enabled_set(app->view_port, false);
    gui_remove_view_port(app->gui, app->view_port);
    view_port_free(app->view_port);
    furi_record_close(RECORD_GUI);
    furi_record_close(RECORD_STORAGE);
    furi_message_queue_free(app->input);
    furi_mutex_free(app->ui.mutex);
    free(app->wbuf);
    free(app->rbuf);
    free(app->zbuf);
    furi_string_free(app->report);
    free(app);
}

int32_t sd_repart32_app(void* p) {
    UNUSED(p);
    App* app = app_alloc();
    bool reboot = false;

    do {
        if(!furi_hal_sd_is_present()) {
            ui_show(app, "SD Repart 32", "Sem cartao SD.", NULL, NULL, "Back = sair", -1);
            wait_ok(app, InputTypeShort);
            break;
        }
        ui_show(
            app,
            "SD Repart 32",
            "Testa o SD e cria",
            "FAT32 de ate 32 GB.",
            "APAGA TUDO NO SD!",
            "OK=seguir Back=sair",
            -1);
        if(!wait_ok(app, InputTypeShort)) break;

        char a[28] = "Cartao: ?", b[28] = "", c[16];
        FuriHalSdInfo info;
        if(furi_hal_sd_info(&info) == FuriStatusOk) {
            fmt_size(c, sizeof(c), info.logical_block_count);
            snprintf(a, sizeof(a), "Cartao: %s", c);
            snprintf(
                b,
                sizeof(b),
                "Fab %02X '%s' v%u.%u",
                info.manufacturer_id,
                info.product_name,
                info.product_revision_major,
                info.product_revision_minor);
        }
        ui_show(app, "Confirmar", a, b, "Segure OK p/ apagar", "Back = sair", -1);
        if(!wait_ok(app, InputTypeLong)) break;

        run(app);
        reboot = wait_ok(app, InputTypeShort);
    } while(false);

    app_free(app);
    if(reboot) {
        Power* power = furi_record_open(RECORD_POWER);
        power_reboot(power, PowerBootModeNormal);
    }
    return 0;
}
