import React, { useEffect, useMemo, useRef, useState } from "react";
import { PxClose, PxSearch, PxCopy, PxCheck } from "./PixelUiIcons";
import { RetroPixelIcon } from "./RetroIcons";

const CATEGORIAS = [
  "Todas",
  "Recon/Nmap",
  "Web/Curl & JQ",
  "Redes/Tshark",
  "Crypto/OpenSSL",
  "Linux/DFIR",
  "MITRE ATT&CK",
];

const CHEATSHEET_ITEMS = [
  // Recon/Nmap
  {
    id: "nmap-servicos",
    categoria: "Recon/Nmap",
    titulo: "Identificação de serviços e versões nas portas do lab",
    comando: "nmap -sV -p 8080,8085,8086,8087,2222 $ALVO",
    tags: ["nmap", "portas", "servicos", "banner"],
  },
  {
    id: "nmap-tcp-rapido",
    categoria: "Recon/Nmap",
    titulo: "Inventário rápido de portas TCP abertas no host local",
    comando: "nmap -sT --top-ports 100 -T4 $ALVO",
    tags: ["nmap", "tcp", "inventario"],
  },
  {
    id: "nc-banner",
    categoria: "Recon/Nmap",
    titulo: "Leitura de banner de serviço TCP com Netcat",
    comando: "nc -nv -w 3 $ALVO 8080",
    tags: ["nc", "netcat", "banner", "tcp"],
  },
  {
    id: "nc-check-portas",
    categoria: "Recon/Nmap",
    titulo: "Verificar conectividade TCP nas portas padrão dos labs",
    comando: "for p in 8080 8085 8086 8087 2222; do nc -zv -w 1 $ALVO $p; done",
    tags: ["nc", "conectividade", "diagnostico"],
  },

  // Web/Curl & JQ
  {
    id: "curl-headers",
    categoria: "Web/Curl & JQ",
    titulo: "Inspecionar cabeçalhos HTTP de resposta (CSP, HSTS, custom headers)",
    comando: "curl -sI http://$ALVO:8085/",
    tags: ["curl", "headers", "http", "web"],
  },
  {
    id: "curl-jq",
    categoria: "Web/Curl & JQ",
    titulo: "Consultar endpoint JSON e formatar saída com jq",
    comando: "curl -s http://$ALVO:8085/api/status | jq .",
    tags: ["curl", "jq", "json", "api"],
  },
  {
    id: "curl-robots",
    categoria: "Web/Curl & JQ",
    titulo: "Checar robots.txt e metadados públicos de aplicação web",
    comando: "curl -s http://$ALVO:8085/robots.txt",
    tags: ["curl", "robots", "web", "enumeracao"],
  },
  {
    id: "curl-header-custom",
    categoria: "Web/Curl & JQ",
    titulo: "Enviar requisição HTTP com cabeçalho de autorização Bearer",
    comando: 'curl -s -H "Authorization: Bearer <TOKEN>" http://$ALVO:8086/api/me | jq .',
    tags: ["curl", "bearer", "jwt", "header"],
  },
  {
    id: "siem-validar-regra",
    categoria: "Web/Curl & JQ",
    titulo: "Validar regra de detecção defensiva no motor SIEM ao vivo (siem-lab :8087)",
    comando: 'curl -sS -X POST http://$ALVO:8087/api/validar-regra -H "Content-Type: application/json" -d \'{"cenario":"cenario-01-bruteforce-ssh","regra":{"filtros":{"event_type":"ssh_auth_fail"}}}\' | jq .',
    tags: ["curl", "jq", "siem", "sigma", "8087", "blue"],
  },

  // Redes/Tshark
  {
    id: "tshark-resumo",
    categoria: "Redes/Tshark",
    titulo: "Listar resumo de pacotes e protocolos de um arquivo PCAP",
    comando: "tshark -r captura.pcap -q -z io,phs",
    tags: ["tshark", "pcap", "protocolos", "redes"],
  },
  {
    id: "tshark-http",
    categoria: "Redes/Tshark",
    titulo: "Filtrar requisições HTTP e URIs em um arquivo PCAP",
    comando: 'tshark -r captura.pcap -Y "http.request" -T fields -e ip.src -e http.host -e http.request.uri',
    tags: ["tshark", "http", "pcap", "filtros"],
  },
  {
    id: "tshark-dns",
    categoria: "Redes/Tshark",
    titulo: "Auditar consultas DNS registradas em captura de rede",
    comando: 'tshark -r captura.pcap -Y "dns.flags.response == 0" -T fields -e dns.qry.name',
    tags: ["tshark", "dns", "pcap"],
  },
  {
    id: "ss-portas-locais",
    categoria: "Redes/Tshark",
    titulo: "Conferir conexões TCP/UDP ativas e sockets em escuta",
    comando: "ss -tulnp",
    tags: ["ss", "sockets", "rede", "linux"],
  },

  // Crypto/OpenSSL
  {
    id: "base64-decode",
    categoria: "Crypto/OpenSSL",
    titulo: "Decodificar payload em Base64 no terminal",
    comando: 'echo "U0VNX0RBRE9T" | base64 -d',
    tags: ["base64", "decode", "encoding"],
  },
  {
    id: "openssl-cert",
    categoria: "Crypto/OpenSSL",
    titulo: "Inspecionar certificado TLS/X.509 (emissor, validade e SANs)",
    comando: "openssl x509 -in certificado.pem -text -noout",
    tags: ["openssl", "x509", "tls", "certificado"],
  },
  {
    id: "sha256-hash",
    categoria: "Crypto/OpenSSL",
    titulo: "Calcular hash SHA-256 de arquivo ou artefato para integridade",
    comando: "sha256sum artefato.bin",
    tags: ["sha256", "hash", "integridade"],
  },
  {
    id: "openssl-dgst",
    categoria: "Crypto/OpenSSL",
    titulo: "Validar assinatura digital com chave pública via OpenSSL",
    comando: "openssl dgst -sha256 -verify pubkey.pem -signature arquivo.sig arquivo.txt",
    tags: ["openssl", "assinatura", "criptografia"],
  },

  // Linux/DFIR
  {
    id: "grep-logs",
    categoria: "Linux/DFIR",
    titulo: "Buscar indicadores e padrões suspeitos recursivamente em logs",
    comando: 'grep -rnE "Failed password|Accepted|ERROR|AMANHECER" /var/log/ ./evidencias/',
    tags: ["grep", "logs", "dfir", "soc"],
  },
  {
    id: "strings-bin",
    categoria: "Linux/DFIR",
    titulo: "Extrair strings legíveis de binário ou dump de memória sintético",
    comando: "strings -n 6 amostra.bin | grep -iE 'flag|amanhecer|http'",
    tags: ["strings", "dfir", "forense", "binario"],
  },
  {
    id: "exiftool-meta",
    categoria: "Linux/DFIR",
    titulo: "Inspecionar metadados EXIF/XMP de imagens e documentos",
    comando: "exiftool evidencia.png",
    tags: ["exiftool", "metadados", "osint", "dfir"],
  },
  {
    id: "journal-timeline",
    categoria: "Linux/DFIR",
    titulo: "Ordenar linha do tempo de eventos e contar IPs mais frequentes",
    comando: "awk '{print $1}' access.log | sort | uniq -c | sort -nr | head -n 15",
    tags: ["awk", "sort", "timeline", "logs", "soc"],
  },
  {
    id: "linux-box-ssh",
    categoria: "Linux/DFIR",
    titulo: "Abrir sessão SSH defensiva no container linux-box (porta 2222)",
    comando: "ssh -p 2222 analista@$ALVO",
    tags: ["ssh", "linux", "linux-box", "2222", "hardening", "devsecops"],
  },

  // MITRE ATT&CK
  {
    id: "mitre-t1595",
    categoria: "MITRE ATT&CK",
    titulo: "TA0043 Reconnaissance — T1595 Active Scanning (detecção via logs de firewall/IDS)",
    comando: 'echo "MITRE T1595 | Alvo monitorado: $ALVO | Telemetria: Firewall/NetFlow/Zeek"',
    tags: ["mitre", "recon", "t1595", "blue"],
  },
  {
    id: "mitre-t1190",
    categoria: "MITRE ATT&CK",
    titulo: "TA0001 Initial Access — T1190 Exploit Public-Facing Application (WAF & patching)",
    comando: 'echo "MITRE T1190 | Alvo: http://$ALVO:8085 | Defesa: WAF + Input Validation + SCA"',
    tags: ["mitre", "t1190", "web", "appsec"],
  },
  {
    id: "mitre-t1059",
    categoria: "MITRE ATT&CK",
    titulo: "TA0002 Execution — T1059 Command & Scripting Interpreter (auditoria de processos)",
    comando: 'echo "MITRE T1059 | Telemetria: Auditd execve / Sysmon Event ID 1 / PowerShell 4104"',
    tags: ["mitre", "t1059", "edr", "soc", "sysmon"],
  },
  {
    id: "mitre-t1071",
    categoria: "MITRE ATT&CK",
    titulo: "TA0011 Command & Control — T1071 Application Layer Protocol (análise HTTP/DNS)",
    comando: 'echo "MITRE T1071 | Alvo: $ALVO | Defesa: Proxy logs + DNS RPZ + Inspeção TLS"',
    tags: ["mitre", "t1071", "c2", "dns", "soc"],
  },
];

function aplicarAlvo(comando, hostKali) {
  const alvo = (hostKali || "192.168.56.1").trim();
  return comando.replace(/\$ALVO/g, alvo);
}

export default function CheatsheetDrawer({ open, hostKali = "192.168.56.1", onClose }) {
  const [busca, setBusca] = useState("");
  const [categoria, setCategoria] = useState("Todas");
  const [copiadoId, setCopiadoId] = useState("");
  const inputRef = useRef(null);

  useEffect(() => {
    if (open) {
      const t = setTimeout(() => {
        inputRef.current?.focus();
      }, 60);
      return () => clearTimeout(t);
    }
    return undefined;
  }, [open]);

  const itensFiltrados = useMemo(() => {
    const q = busca.trim().toLowerCase();
    return CHEATSHEET_ITEMS.filter((item) => {
      if (categoria !== "Todas" && item.categoria !== categoria) return false;
      if (!q) return true;
      const blob = `${item.categoria} ${item.titulo} ${item.comando} ${(item.tags || []).join(" ")}`.toLowerCase();
      return blob.includes(q);
    });
  }, [busca, categoria]);

  function handleCopiar(item) {
    const resolvido = aplicarAlvo(item.comando, hostKali);
    navigator.clipboard?.writeText(resolvido);
    setCopiadoId(item.id);
    setTimeout(() => {
      setCopiadoId((prev) => (prev === item.id ? "" : prev));
    }, 1600);
  }

  if (!open) return null;

  return (
    <div
      className="cheatsheet-backdrop"
      role="presentation"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose?.();
      }}
    >
      <aside
        className="cheatsheet-drawer"
        role="dialog"
        aria-modal="true"
        aria-label="Cheatsheet de Comandos Kali e Referência Defensiva"
      >
        <div className="cheatsheet-header">
          <div className="row" style={{ gap: 10 }}>
            <RetroPixelIcon name="terminal" size={22} />
            <div>
              <h2 className="cheatsheet-title">Cheatsheet Rápido</h2>
              <small className="cheatsheet-sub">
                <code>$ALVO</code> resolvido para <strong>{hostKali || "192.168.56.1"}</strong> · Atalho{" "}
                <kbd>?</kbd> / <kbd>Esc</kbd>
              </small>
            </div>
          </div>
          <button
            type="button"
            className="icon-btn"
            onClick={onClose}
            aria-label="Fechar Cheatsheet"
            title="Fechar (Esc)"
          >
            <PxClose size={16} />
          </button>
        </div>

        <div className="cheatsheet-controls">
          <div className="kali-search-input-wrap">
            <PxSearch size={15} color="var(--info)" />
            <input
              ref={inputRef}
              type="text"
              value={busca}
              onChange={(e) => setBusca(e.target.value)}
              placeholder="Buscar comando, ferramenta ou tática MITRE..."
            />
            {busca && (
              <button
                type="button"
                className="icon-btn"
                style={{ width: 24, height: 24 }}
                onClick={() => setBusca("")}
                title="Limpar busca"
              >
                <PxClose size={12} />
              </button>
            )}
          </div>

          <div className="cheatsheet-cats" role="tablist" aria-label="Categorias do Cheatsheet">
            {CATEGORIAS.map((cat) => (
              <button
                key={cat}
                type="button"
                role="tab"
                aria-selected={categoria === cat}
                className={`kali-chip ${categoria === cat ? "active" : ""}`}
                onClick={() => setCategoria(cat)}
              >
                {cat}
              </button>
            ))}
          </div>
        </div>

        <div className="cheatsheet-list">
          {itensFiltrados.length === 0 ? (
            <div className="empty-filter-state" style={{ marginTop: 12 }}>
              <p style={{ margin: "0 0 8px", color: "var(--muted)" }}>
                Nenhum comando encontrado para <strong>"{busca}"</strong>.
              </p>
              <button
                type="button"
                className="btn btn-sec btn-sm"
                onClick={() => {
                  setBusca("");
                  setCategoria("Todas");
                }}
              >
                Mostrar todos
              </button>
            </div>
          ) : (
            itensFiltrados.map((item) => {
              const resolvido = aplicarAlvo(item.comando, hostKali);
              const copiado = copiadoId === item.id;
              return (
                <div key={item.id} className="cheatsheet-item">
                  <div className="cheatsheet-item-top">
                    <span className="badge neon">{item.categoria}</span>
                    <button
                      type="button"
                      className={`btn btn-sm ${copiado ? "btn-cyan" : "btn-sec"}`}
                      onClick={() => handleCopiar(item)}
                    >
                      {copiado ? <PxCheck size={13} /> : <PxCopy size={13} />}
                      {copiado ? "Copiado!" : "Copiar"}
                    </button>
                  </div>
                  <p className="cheatsheet-desc">{item.titulo}</p>
                  <pre className="cheatsheet-code">
                    <code>{resolvido}</code>
                  </pre>
                </div>
              );
            })
          )}
        </div>
      </aside>
    </div>
  );
}
