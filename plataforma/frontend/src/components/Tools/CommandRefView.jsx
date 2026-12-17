import React from "react";

const COMANDOS = [
  ["nc (Netcat)", "Conectar em portas TCP/UDP, ler banners e testar serviços manualmente.", "-n (sem DNS), -v (detalhado), -z (verifica porta), -u (UDP), -w 2 (timeout)"],
  ["nmap", "Mapeamento de portas abertas e identificação de serviços no alvo do lab.", "-p (portas), -sV (versão do serviço), -Pn (sem ping prévio)"],
  ["curl", "Fazer requisições HTTP e inspecionar cabeçalhos ou baixar arquivos de texto.", "-i (mostra cabeçalhos), -I (só cabeçalhos), -o arquivo (salva saída)"],
  ["file / strings", "Identificar o tipo real de um arquivo e listar textos legíveis embutidos.", "file arquivo, strings -n 6 arquivo"],
  ["exiftool", "Ler metadados de imagens, PDFs e documentos para revisão de privacidade.", "exiftool arquivo (exibe autor, datas e comentários)"],
  ["grep", "Filtrar linhas específicas em logs ou arquivos grandes de texto.", "-i (ignora maiúsculas), -n (linha), -r (recursivo)"],
  ["tshark / tcpdump", "Inspecionar pacotes de rede em arquivos .pcap.", "-r arquivo.pcap, -Y \"http\" (filtro no tshark)"],
];

export default function CommandRefView() {
  return (
    <section>
      <div className="card">
        <h1>Referência Rápida de Comandos</h1>
        <p style={{ color: "var(--muted)", marginTop: 0 }}>
          Resumo conceitual das ferramentas de diagnóstico usadas ao longo das trilhas em ambiente isolado.
        </p>
        <table>
          <thead>
            <tr>
              <th>Ferramenta</th>
              <th>Para que serve</th>
              <th>Parâmetros comuns</th>
            </tr>
          </thead>
          <tbody>
            {COMANDOS.map(([nome, desc, params]) => (
              <tr key={nome}>
                <td><code>{nome}</code></td>
                <td>{desc}</td>
                <td><code>{params}</code></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
