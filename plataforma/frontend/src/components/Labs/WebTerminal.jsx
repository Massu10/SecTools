import React, { useEffect, useRef, useState } from "react";
import { Terminal, Play, Trash2, Send } from "lucide-react";
import { api } from "../../api";

function gerarAtalhos(lab) {
  const urlLocal = lab?.como_rodar?.url_local || "";
  if (urlLocal) {
    const dockerUrl = urlLocal.replace("http://127.0.0.1:8085", "http://web-labs:8085");
    return [
      `curl -i ${dockerUrl}`,
      `curl -s ${dockerUrl} | head -n 40`,
      "curl -s http://web-labs:8085/robots.txt",
      "ls -la /labs/comum",
    ];
  }
  return [
    "nc -zv -w 2 $ALVO 2121 8080 9001 9002 4444",
    "printf 'INFO\\nQUIT\\n' | nc -w 2 $ALVO 2121",
    "curl -i http://$ALVO:8080/",
    "ls -la /labs/comum",
  ];
}

export default function WebTerminal({ lab, labOnline, onStartLab, acaoEmCurso }) {
  const [cwd, setCwd] = useState("/tmp/lab");
  const [comando, setComando] = useState("");
  const [executando, setExecutando] = useState(false);
  const [historico, setHistorico] = useState([]);
  const [cmdHistory, setCmdHistory] = useState([]);
  const [histIdx, setHistIdx] = useState(-1);
  const outputRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    setCwd("/tmp/lab");
    setHistorico([]);
    setComando("");
    setHistIdx(-1);
  }, [lab.id]);

  useEffect(() => {
    if (outputRef.current) {
      outputRef.current.scrollTop = outputRef.current.scrollHeight;
    }
  }, [historico, executando]);

  async function rodarComando(cmdTexto) {
    const limpo = (cmdTexto ?? comando).trim();
    if (!limpo || executando) return;

    if (limpo === "clear") {
      setHistorico([]);
      setComando("");
      return;
    }

    setCmdHistory((prev) => [limpo, ...prev.slice(0, 49)]);
    setHistIdx(-1);
    setComando("");
    setExecutando(true);

    const cwdAntes = cwd;
    try {
      const res = await api.executarTerminal(lab.id, limpo, cwdAntes);
      setCwd(res.cwd || cwdAntes);
      setHistorico((prev) => [
        ...prev,
        {
          id: Date.now() + Math.random(),
          cwd: cwdAntes,
          cmd: limpo,
          stdout: res.stdout || "",
          stderr: res.stderr || "",
          exitCode: res.exit_code,
        },
      ]);
    } catch (err) {
      setHistorico((prev) => [
        ...prev,
        {
          id: Date.now() + Math.random(),
          cwd: cwdAntes,
          cmd: limpo,
          stdout: "",
          stderr: err.message || "Falha ao executar comando.",
          exitCode: 1,
        },
      ]);
    } finally {
      setExecutando(false);
      setTimeout(() => inputRef.current?.focus(), 30);
    }
  }

  function handleKeyDown(e) {
    if (e.key === "ArrowUp") {
      e.preventDefault();
      if (cmdHistory.length === 0) return;
      const next = Math.min(histIdx + 1, cmdHistory.length - 1);
      setHistIdx(next);
      setComando(cmdHistory[next]);
    } else if (e.key === "ArrowDown") {
      e.preventDefault();
      if (histIdx <= 0) {
        setHistIdx(-1);
        setComando("");
      } else {
        const next = histIdx - 1;
        setHistIdx(next);
        setComando(cmdHistory[next]);
      }
    }
  }

  if (!labOnline) {
    return (
      <div className="web-terminal-locked">
        <Terminal size={28} color="var(--neon-cyan)" />
        <h3>Terminal Web Integrado</h3>
        <p style={{ color: "var(--muted)", maxWidth: 520, margin: "6px auto 16px" }}>
          Inicie este laboratório com 1 clique para abrir o shell conectado ao container{" "}
          <code>amanhecer-lab01-atacante</code> (com <code>$ALVO</code>, <code>$WEB_ALVO</code> e{" "}
          <code>$WL</code> pré-configurados).
        </p>
        <button
          type="button"
          className="btn btn-cyan"
          disabled={Boolean(acaoEmCurso)}
          onClick={onStartLab}
        >
          <Play size={15} />
          {acaoEmCurso ? "Iniciando..." : "Iniciar Lab e Ativar Terminal"}
        </button>
      </div>
    );
  }

  const atalhos = gerarAtalhos(lab);

  return (
    <div className="web-terminal">
      <div className="term-header">
        <div className="row" style={{ gap: 8 }}>
          <span className="status-dot online" />
          <strong>amanhecer@atacante:{cwd}</strong>
          <span className="badge accent">timeout 15s</span>
        </div>
        <button
          type="button"
          className="btn btn-sec btn-sm"
          onClick={() => setHistorico([])}
          title="Limpar tela do terminal"
        >
          <Trash2 size={13} /> Limpar
        </button>
      </div>

      <div className="term-chips">
        <span style={{ fontSize: "0.74rem", color: "var(--muted)" }}>Atalhos:</span>
        {atalhos.map((cmd, idx) => (
          <button
            key={idx}
            type="button"
            className="term-chip"
            disabled={executando}
            onClick={() => rodarComando(cmd)}
          >
            {cmd}
          </button>
        ))}
      </div>

      <div className="term-output" ref={outputRef} onClick={() => inputRef.current?.focus()}>
        {historico.length === 0 ? (
          <div className="term-welcome">
            <div>Amanhecer Labs — Shell Integrado do Container Atacante</div>
            <div>
              Variáveis prontas: <code>$ALVO=alvo-rede</code> ·{" "}
              <code>$WEB_ALVO=http://web-labs:8085</code> ·{" "}
              <code>$WL=/labs/comum/wordlist-lab.txt</code>
            </div>
            <div>Digite qualquer comando abaixo (ex.: curl, nc, john, openssl, python3, grep) ou clique em um atalho.</div>
          </div>
        ) : (
          historico.map((item) => (
            <div className="term-entry" key={item.id}>
              <div className="term-cmd-line">
                <span className="term-prompt">atacante:{item.cwd}$</span>{" "}
                <span className="term-cmd-text">{item.cmd}</span>
                {item.exitCode !== 0 && (
                  <span className="term-exit-err">exit {item.exitCode}</span>
                )}
              </div>
              {item.stdout && <pre className="term-stdout">{item.stdout}</pre>}
              {item.stderr && <pre className="term-stderr">{item.stderr}</pre>}
            </div>
          ))
        )}
        {executando && <div className="term-running">Executando comando...</div>}
      </div>

      <form
        className="term-input-row"
        onSubmit={(e) => {
          e.preventDefault();
          rodarComando(comando);
        }}
      >
        <span className="term-prompt-inline">$</span>
        <input
          ref={inputRef}
          type="text"
          value={comando}
          onChange={(e) => setComando(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Digite um comando Linux/Kali (ex: curl -i $WEB_ALVO/headers-audit/)..."
          disabled={executando}
          autoComplete="off"
          spellCheck={false}
        />
        <button type="submit" className="btn btn-cyan btn-sm" disabled={executando || !comando.trim()}>
          <Send size={14} />
          Executar
        </button>
      </form>
    </div>
  );
}
