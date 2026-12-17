import React, { useRef, useState } from "react";
import { Upload, Shield, Trash2 } from "lucide-react";
import { api } from "../../api";

export default function HashAnalyzerView() {
  const [texto, setTexto] = useState("");
  const [resultados, setResultados] = useState([]);
  const [resumo, setResumo] = useState("");
  const [drag, setDrag] = useState(false);
  const fileRef = useRef(null);

  async function analisar(valor = texto) {
    if (!valor.trim()) return;
    const data = await api.analisarHashes(valor);
    setResultados(data.resultados || []);
    setResumo(`${data.total} linha(s) analisada(s).`);
  }

  function lerArquivo(file) {
    const reader = new FileReader();
    reader.onload = () => {
      const content = String(reader.result || "");
      setTexto(content);
      analisar(content);
    };
    reader.readAsText(file);
  }

  return (
    <section>
      <div className="card">
        <h1>Analisador Local de Hashes</h1>
        <p style={{ color: "var(--muted)", marginTop: 0 }}>
          Envie um arquivo <code>.txt</code> do laboratório ou cole linhas (<code>hash</code> ou{" "}
          <code>usuario:hash</code>) para identificar o formato provável e a recomendação defensiva.
        </p>

        <div
          className={`dropzone ${drag ? "drag" : ""}`}
          onClick={() => fileRef.current?.click()}
          onDragOver={(e) => {
            e.preventDefault();
            setDrag(true);
          }}
          onDragLeave={() => setDrag(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDrag(false);
            if (e.dataTransfer.files[0]) lerArquivo(e.dataTransfer.files[0]);
          }}
        >
          <Upload size={18} style={{ verticalAlign: "middle", marginRight: 8 }} />
          Clique para selecionar um arquivo (.txt / .hash) ou arraste e solte aqui
          <input
            ref={fileRef}
            type="file"
            style={{ display: "none" }}
            accept=".txt,.hash,.log,text/plain"
            onChange={(e) => e.target.files[0] && lerArquivo(e.target.files[0])}
          />
        </div>

        <textarea
          value={texto}
          onChange={(e) => setTexto(e.target.value)}
          placeholder={"Cole uma ou mais linhas de hash aqui...\nExemplo:\noperador:5d41402abc4b2a76b9719d911017c592"}
        />

        <div className="row" style={{ marginTop: 12 }}>
          <button className="btn" onClick={() => analisar()}>
            <Shield size={15} /> Analisar Hashes
          </button>
          <button
            className="btn btn-sec"
            onClick={() => {
              setTexto("");
              setResultados([]);
              setResumo("");
            }}
          >
            <Trash2 size={15} /> Limpar
          </button>
          {resumo && <span style={{ color: "var(--neon-cyan)", fontSize: "0.86rem" }}>{resumo}</span>}
        </div>

        {resultados.length > 0 && (
          <table>
            <thead>
              <tr>
                <th>Usuário</th>
                <th>Hash</th>
                <th>Formato Provável</th>
                <th>Avaliação Defensiva</th>
              </tr>
            </thead>
            <tbody>
              {resultados.map((item, idx) => {
                const cls = item.nivel === "forte" ? "ok" : item.nivel === "fraco" ? "danger" : "warn";
                return (
                  <tr key={idx}>
                    <td>{item.usuario || "—"}</td>
                    <td className="hash-cell">{item.hash}</td>
                    <td>
                      <span className={`badge ${cls}`}>{item.formato}</span>
                    </td>
                    <td>{item.explicacao}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
    </section>
  );
}
