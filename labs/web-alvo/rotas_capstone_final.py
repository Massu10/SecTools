#!/usr/bin/env python3
"""rotas_capstone_final.py — 30 rotas sintéticas read-only (ordens 531..560) para DB 03, Mobile 03, OT 03, Rev 03 e AD 03."""

from __future__ import annotations
import base64
import json
from typing import Any


def _b64(texto: str) -> str:
    return base64.b64encode(texto.encode("utf-8")).decode("ascii")


def _hex(texto: str) -> str:
    return texto.encode("utf-8").hex()


CENARIOS_CAPSTONE_FINAL: list[dict[str, Any]] = [
  {
    "ordem": 531,
    "id": "db-531-datalake-zonas",
    "codigo": "DB-531",
    "trilha_id": "trilha-database-datalakes-vector",
    "equipe": "database",
    "rota": "/db03/datalake-zonas",
    "header_nome": "X-DB03-Lake",
    "flags": [
      "FLAG{cap_531_audit}",
      "FLAG{cap_531_evidencia}",
      "FLAG{cap_531_hardening}"
    ],
    "payload": {
      "cenario_id": "db-531-datalake-zonas",
      "codigo": "DB-531",
      "categoria": "DATABASE",
      "controles_defensivos": [
        "Bucket isolado por camada e domínio",
        "Mascaramento antes da promoção para Gold",
        "Bloqueio de exportação não autorizada"
      ]
    }
  },
  {
    "ordem": 532,
    "id": "db-532-bigquery-snowflake-iam",
    "codigo": "DB-532",
    "trilha_id": "trilha-database-datalakes-vector",
    "equipe": "database",
    "rota": "/db03/warehouse-iam",
    "header_nome": "X-DB03-DW",
    "flags": [
      "FLAG{cap_532_audit}",
      "FLAG{cap_532_evidencia}",
      "FLAG{cap_532_hardening}"
    ],
    "payload": {
      "cenario_id": "db-532-bigquery-snowflake-iam",
      "codigo": "DB-532",
      "categoria": "DATABASE",
      "controles_defensivos": [
        "Authorized Views em vez de SELECT direto",
        "RBAC separado (engenheiro vs analista)",
        "Política de expiração de tabelas temporárias"
      ]
    }
  },
  {
    "ordem": 533,
    "id": "db-533-mascaramento-dinamico",
    "codigo": "DB-533",
    "trilha_id": "trilha-database-datalakes-vector",
    "equipe": "database",
    "rota": "/db03/dynamic-masking",
    "header_nome": "X-DB03-Mask",
    "flags": [
      "FLAG{cap_533_audit}",
      "FLAG{cap_533_evidencia}",
      "FLAG{cap_533_hardening}"
    ],
    "payload": {
      "cenario_id": "db-533-mascaramento-dinamico",
      "codigo": "DB-533",
      "categoria": "DATABASE",
      "controles_defensivos": [
        "Dynamic Data Masking por papel",
        "Tokenização reversível apenas em cofre",
        "Bloqueio de re-identificação por junção"
      ]
    }
  },
  {
    "ordem": 534,
    "id": "db-534-auditoria-queries-custos",
    "codigo": "DB-534",
    "trilha_id": "trilha-database-datalakes-vector",
    "equipe": "database",
    "rota": "/db03/query-audit",
    "header_nome": "X-DB03-Audit",
    "flags": [
      "FLAG{cap_534_audit}",
      "FLAG{cap_534_evidencia}",
      "FLAG{cap_534_hardening}"
    ],
    "payload": {
      "cenario_id": "db-534-auditoria-queries-custos",
      "codigo": "DB-534",
      "categoria": "DATABASE",
      "controles_defensivos": [
        "Alerta para consultas de exportação em massa",
        "Quotas diárias de bytes escaneados",
        "Log imutável de acessos analíticos"
      ]
    }
  },
  {
    "ordem": 535,
    "id": "db-535-vectordb-governance",
    "codigo": "DB-535",
    "trilha_id": "trilha-database-datalakes-vector",
    "equipe": "database",
    "rota": "/db03/vectordb-sec",
    "header_nome": "X-DB03-Vec",
    "flags": [
      "FLAG{cap_535_audit}",
      "FLAG{cap_535_evidencia}",
      "FLAG{cap_535_hardening}"
    ],
    "payload": {
      "cenario_id": "db-535-vectordb-governance",
      "codigo": "DB-535",
      "categoria": "DATABASE",
      "controles_defensivos": [
        "Namespace isolado por cliente/tenant",
        "Remoção sincronizada de embeddings (LGPD)",
        "TLS mútuo e autenticação obrigatória"
      ],
      "artefato_relacionado": "/artefatos/rag-corpus-audit.jsonl"
    }
  },
  {
    "ordem": 536,
    "id": "db-536-datalake-boss",
    "codigo": "DB-536",
    "trilha_id": "trilha-database-datalakes-vector",
    "equipe": "database",
    "rota": "/db03/datalake-boss",
    "header_nome": "X-DB03-Boss",
    "flags": [
      "FLAG{cap_536_audit}",
      "FLAG{cap_536_evidencia}",
      "FLAG{cap_536_hardening}"
    ],
    "payload": {
      "cenario_id": "db-536-datalake-boss",
      "codigo": "DB-536",
      "categoria": "DATABASE",
      "controles_defensivos": [
        "Authorized Views + masking dinâmico",
        "Monitoramento de exportação em massa",
        "ACL obrigatória antes da busca vetorial"
      ]
    }
  },
  {
    "ordem": 537,
    "id": "mob-537-android-manifest-real",
    "codigo": "MOB-537",
    "trilha_id": "trilha-mobile-webviews-pinning-attest",
    "equipe": "mobile",
    "rota": "/mob03/manifest-audit",
    "header_nome": "X-Mob03-Manifest",
    "flags": [
      "FLAG{cap_537_audit}",
      "FLAG{cap_537_evidencia}",
      "FLAG{cap_537_hardening}"
    ],
    "payload": {
      "cenario_id": "mob-537-android-manifest-real",
      "codigo": "MOB-537",
      "categoria": "MOBILE",
      "controles_defensivos": [
        "android:allowBackup='false'",
        "android:debuggable='false'",
        "android:usesCleartextTraffic='false'"
      ],
      "artefato_relacionado": "/artefatos/android-manifest.xml"
    }
  },
  {
    "ordem": 538,
    "id": "mob-538-webview-hardening",
    "codigo": "MOB-538",
    "trilha_id": "trilha-mobile-webviews-pinning-attest",
    "equipe": "mobile",
    "rota": "/mob03/webview-sec",
    "header_nome": "X-Mob03-WebView",
    "flags": [
      "FLAG{cap_538_audit}",
      "FLAG{cap_538_evidencia}",
      "FLAG{cap_538_hardening}"
    ],
    "payload": {
      "cenario_id": "mob-538-webview-hardening",
      "codigo": "MOB-538",
      "categoria": "MOBILE",
      "controles_defensivos": [
        "Desabilitar setAllowFileAccess e acesso universal",
        "Allowlist de domínios HTTPS no WebViewClient",
        "Evitar addJavascriptInterface em páginas externas"
      ]
    }
  },
  {
    "ordem": 539,
    "id": "mob-539-applinks-universallinks",
    "codigo": "MOB-539",
    "trilha_id": "trilha-mobile-webviews-pinning-attest",
    "equipe": "mobile",
    "rota": "/mob03/deep-links",
    "header_nome": "X-Mob03-Links",
    "flags": [
      "FLAG{cap_539_audit}",
      "FLAG{cap_539_evidencia}",
      "FLAG{cap_539_hardening}"
    ],
    "payload": {
      "cenario_id": "mob-539-applinks-universallinks",
      "codigo": "MOB-539",
      "categoria": "MOBILE",
      "controles_defensivos": [
        "android:autoVerify='true' com assetlinks.json",
        "Sanitizar todos os parâmetros recebidos via Intent",
        "Nunca repassar tokens em URLs de deep link"
      ],
      "artefato_relacionado": "/artefatos/android-manifest.xml"
    }
  },
  {
    "ordem": 540,
    "id": "mob-540-certificate-pinning",
    "codigo": "MOB-540",
    "trilha_id": "trilha-mobile-webviews-pinning-attest",
    "equipe": "mobile",
    "rota": "/mob03/cert-pinning",
    "header_nome": "X-Mob03-Pin",
    "flags": [
      "FLAG{cap_540_audit}",
      "FLAG{cap_540_evidencia}",
      "FLAG{cap_540_hardening}"
    ],
    "payload": {
      "cenario_id": "mob-540-certificate-pinning",
      "codigo": "MOB-540",
      "categoria": "MOBILE",
      "controles_defensivos": [
        "Pinning via hash SPKI (chave pública)",
        "Sempre incluir ao menos 1 pin de backup",
        "Testar rotação em staging antes do deploy"
      ]
    }
  },
  {
    "ordem": 541,
    "id": "mob-541-play-integrity-attest",
    "codigo": "MOB-541",
    "trilha_id": "trilha-mobile-webviews-pinning-attest",
    "equipe": "mobile",
    "rota": "/mob03/attestation",
    "header_nome": "X-Mob03-Attest",
    "flags": [
      "FLAG{cap_541_audit}",
      "FLAG{cap_541_evidencia}",
      "FLAG{cap_541_hardening}"
    ],
    "payload": {
      "cenario_id": "mob-541-play-integrity-attest",
      "codigo": "MOB-541",
      "categoria": "MOBILE",
      "controles_defensivos": [
        "Verificação sempre realizada no backend",
        "Nonce único de curta validade por requisição",
        "Combinar com rate limit e OAuth2 PKCE"
      ]
    }
  },
  {
    "ordem": 542,
    "id": "mob-542-mobile-boss",
    "codigo": "MOB-542",
    "trilha_id": "trilha-mobile-webviews-pinning-attest",
    "equipe": "mobile",
    "rota": "/mob03/mobile-boss",
    "header_nome": "X-Mob03-Boss",
    "flags": [
      "FLAG{cap_542_audit}",
      "FLAG{cap_542_evidencia}",
      "FLAG{cap_542_hardening}"
    ],
    "payload": {
      "cenario_id": "mob-542-mobile-boss",
      "codigo": "MOB-542",
      "categoria": "MOBILE",
      "controles_defensivos": [
        "Manifest sem debuggable nem cleartext",
        "App Links HTTPS validados",
        "Atestação verificada no servidor com nonce"
      ],
      "artefato_relacionado": "/artefatos/android-manifest.xml"
    }
  },
  {
    "ordem": 543,
    "id": "ot-543-modbus-tcp-audit",
    "codigo": "OT-543",
    "trilha_id": "trilha-ot-protocolos-iec62443",
    "equipe": "ot",
    "rota": "/ot03/modbus-tcp",
    "header_nome": "X-OT03-Modbus",
    "flags": [
      "FLAG{cap_543_audit}",
      "FLAG{cap_543_evidencia}",
      "FLAG{cap_543_hardening}"
    ],
    "payload": {
      "cenario_id": "ot-543-modbus-tcp-audit",
      "codigo": "OT-543",
      "categoria": "OT",
      "controles_defensivos": [
        "Allowlist de Function Codes por equipamento",
        "Detecção passiva de escritas fora de janela",
        "Isolamento de CLPs sem auth nativa"
      ],
      "artefato_relacionado": "/artefatos/modbus-telemetry.csv"
    }
  },
  {
    "ordem": 544,
    "id": "ot-544-dnp3-secure-auth",
    "codigo": "OT-544",
    "trilha_id": "trilha-ot-protocolos-iec62443",
    "equipe": "ot",
    "rota": "/ot03/dnp3-sa",
    "header_nome": "X-OT03-DNP3",
    "flags": [
      "FLAG{cap_544_audit}",
      "FLAG{cap_544_evidencia}",
      "FLAG{cap_544_hardening}"
    ],
    "payload": {
      "cenario_id": "ot-544-dnp3-secure-auth",
      "codigo": "OT-544",
      "categoria": "OT",
      "controles_defensivos": [
        "DNP3 Secure Authentication sobre TLS",
        "Segmentação estrita da rede SCADA",
        "Alertas para reinícios inesperados de RTU"
      ]
    }
  },
  {
    "ordem": 545,
    "id": "ot-545-opcua-mtls",
    "codigo": "OT-545",
    "trilha_id": "trilha-ot-protocolos-iec62443",
    "equipe": "ot",
    "rota": "/ot03/opcua-sec",
    "header_nome": "X-OT03-OPCUA",
    "flags": [
      "FLAG{cap_545_audit}",
      "FLAG{cap_545_evidencia}",
      "FLAG{cap_545_hardening}"
    ],
    "payload": {
      "cenario_id": "ot-545-opcua-mtls",
      "codigo": "OT-545",
      "categoria": "OT",
      "controles_defensivos": [
        "SecurityPolicy Basic256Sha256 SignAndEncrypt",
        "Desabilitar login anônimo",
        "Revisar trust list de certificados"
      ]
    }
  },
  {
    "ordem": 546,
    "id": "ot-546-bacnet-predial",
    "codigo": "OT-546",
    "trilha_id": "trilha-ot-protocolos-iec62443",
    "equipe": "ot",
    "rota": "/ot03/bacnet-bms",
    "header_nome": "X-OT03-BACnet",
    "flags": [
      "FLAG{cap_546_audit}",
      "FLAG{cap_546_evidencia}",
      "FLAG{cap_546_hardening}"
    ],
    "payload": {
      "cenario_id": "ot-546-bacnet-predial",
      "codigo": "OT-546",
      "categoria": "OT",
      "controles_defensivos": [
        "Nunca expor porta UDP 47808 publicamente",
        "Adoção gradual de BACnet/SC (TLS)",
        "Acesso de manutenção apenas via jump host MFA"
      ]
    }
  },
  {
    "ordem": 547,
    "id": "ot-547-iec62443-zonas",
    "codigo": "OT-547",
    "trilha_id": "trilha-ot-protocolos-iec62443",
    "equipe": "ot",
    "rota": "/ot03/iec62443",
    "header_nome": "X-OT03-IEC",
    "flags": [
      "FLAG{cap_547_audit}",
      "FLAG{cap_547_evidencia}",
      "FLAG{cap_547_hardening}"
    ],
    "payload": {
      "cenario_id": "ot-547-iec62443-zonas",
      "codigo": "OT-547",
      "categoria": "OT",
      "controles_defensivos": [
        "Inventário de ativos por zona",
        "Conduítes com inspeção profunda ICS",
        "Diodo de dados para telemetria ao SOC"
      ]
    }
  },
  {
    "ordem": 548,
    "id": "ot-548-ot-protocolos-boss",
    "codigo": "OT-548",
    "trilha_id": "trilha-ot-protocolos-iec62443",
    "equipe": "ot",
    "rota": "/ot03/ot-boss",
    "header_nome": "X-OT03-Boss",
    "flags": [
      "FLAG{cap_548_audit}",
      "FLAG{cap_548_evidencia}",
      "FLAG{cap_548_hardening}"
    ],
    "payload": {
      "cenario_id": "ot-548-ot-protocolos-boss",
      "codigo": "OT-548",
      "categoria": "OT",
      "controles_defensivos": [
        "Inspeção passiva de Modbus/DNP3",
        "OPC UA sem SecurityPolicy None",
        "DMZ industrial com jump host MFA"
      ],
      "artefato_relacionado": "/artefatos/modbus-telemetry.csv"
    }
  },
  {
    "ordem": 549,
    "id": "rev-549-pe-headers-aslr",
    "codigo": "REV-549",
    "trilha_id": "trilha-reversa-pe-macros-memory",
    "equipe": "reversing",
    "rota": "/rev03/pe-headers",
    "header_nome": "X-Rev03-PE",
    "flags": [
      "FLAG{cap_549_audit}",
      "FLAG{cap_549_evidencia}",
      "FLAG{cap_549_hardening}"
    ],
    "payload": {
      "cenario_id": "rev-549-pe-headers-aslr",
      "codigo": "REV-549",
      "categoria": "REVERSING",
      "controles_defensivos": [
        "Confirmar ASLR, DEP e Control Flow Guard",
        "Validar assinatura digital Authenticode",
        "Identificar seções com alta entropia"
      ]
    }
  },
  {
    "ordem": 550,
    "id": "rev-550-triagem-office-pdf",
    "codigo": "REV-550",
    "trilha_id": "trilha-reversa-pe-macros-memory",
    "equipe": "reversing",
    "rota": "/rev03/doc-triage",
    "header_nome": "X-Rev03-Doc",
    "flags": [
      "FLAG{cap_550_audit}",
      "FLAG{cap_550_evidencia}",
      "FLAG{cap_550_hardening}"
    ],
    "payload": {
      "cenario_id": "rev-550-triagem-office-pdf",
      "codigo": "REV-550",
      "categoria": "REVERSING",
      "controles_defensivos": [
        "Inspeção em sandbox isolada/offline",
        "Bloqueio de macros vindas da internet (MOTW)",
        "Extração estática de metadados e indicadores"
      ]
    }
  },
  {
    "ordem": 551,
    "id": "rev-551-entropia-packers",
    "codigo": "REV-551",
    "trilha_id": "trilha-reversa-pe-macros-memory",
    "equipe": "reversing",
    "rota": "/rev03/entropy-tri",
    "header_nome": "X-Rev03-Ent",
    "flags": [
      "FLAG{cap_551_audit}",
      "FLAG{cap_551_evidencia}",
      "FLAG{cap_551_hardening}"
    ],
    "payload": {
      "cenario_id": "rev-551-entropia-packers",
      "codigo": "REV-551",
      "categoria": "REVERSING",
      "controles_defensivos": [
        "Comparar entropia esperada vs anormal",
        "Correlacionar imports legítimos vs anômalos",
        "Priorizar assinatura + procedência"
      ]
    }
  },
  {
    "ordem": 552,
    "id": "rev-552-memory-safety-c-cpp",
    "codigo": "REV-552",
    "trilha_id": "trilha-reversa-pe-macros-memory",
    "equipe": "reversing",
    "rota": "/rev03/memory-cpp",
    "header_nome": "X-Rev03-Mem",
    "flags": [
      "FLAG{cap_552_audit}",
      "FLAG{cap_552_evidencia}",
      "FLAG{cap_552_hardening}"
    ],
    "payload": {
      "cenario_id": "rev-552-memory-safety-c-cpp",
      "codigo": "REV-552",
      "categoria": "REVERSING",
      "controles_defensivos": [
        "Substituir funções inseguras por bounded APIs",
        "Compilar com -fstack-protector-strong e ASan",
        "Smart pointers e RAII em C++ moderno"
      ]
    }
  },
  {
    "ordem": 553,
    "id": "rev-553-rust-unsafe-audit",
    "codigo": "REV-553",
    "trilha_id": "trilha-reversa-pe-macros-memory",
    "equipe": "reversing",
    "rota": "/rev03/rust-safe",
    "header_nome": "X-Rev03-Rust",
    "flags": [
      "FLAG{cap_553_audit}",
      "FLAG{cap_553_evidencia}",
      "FLAG{cap_553_hardening}"
    ],
    "payload": {
      "cenario_id": "rev-553-rust-unsafe-audit",
      "codigo": "REV-553",
      "categoria": "REVERSING",
      "controles_defensivos": [
        "Reescrever parsers de rede/arquivo em Rust",
        "Restringir e revisar 100% dos blocos unsafe",
        "Usar cargo-audit e fuzzing contínuo"
      ]
    }
  },
  {
    "ordem": 554,
    "id": "rev-554-binarios-seguros-boss",
    "codigo": "REV-554",
    "trilha_id": "trilha-reversa-pe-macros-memory",
    "equipe": "reversing",
    "rota": "/rev03/rev-boss",
    "header_nome": "X-Rev03-Boss",
    "flags": [
      "FLAG{cap_554_audit}",
      "FLAG{cap_554_evidencia}",
      "FLAG{cap_554_hardening}"
    ],
    "payload": {
      "cenario_id": "rev-554-binarios-seguros-boss",
      "codigo": "REV-554",
      "categoria": "REVERSING",
      "controles_defensivos": [
        "Mitigações ASLR/DEP/CFG verificadas",
        "Bloqueio de macros não confiáveis (MOTW)",
        "Estratégia memory-safe para novos parsers"
      ]
    }
  },
  {
    "ordem": 555,
    "id": "ad-555-tier0-isolation",
    "codigo": "AD-555",
    "trilha_id": "trilha-ad-tier0-paw-bloodhound",
    "equipe": "ad",
    "rota": "/ad03/tier0-model",
    "header_nome": "X-AD03-Tier0",
    "flags": [
      "FLAG{cap_555_audit}",
      "FLAG{cap_555_evidencia}",
      "FLAG{cap_555_hardening}"
    ],
    "payload": {
      "cenario_id": "ad-555-tier0-isolation",
      "codigo": "AD-555",
      "categoria": "AD",
      "controles_defensivos": [
        "Zero logon Tier 0 em estações Tier 2",
        "Protected Users group para contas privilegiadas",
        "Separar administração em contas dedicadas"
      ]
    }
  },
  {
    "ordem": 556,
    "id": "ad-556-paw-workstations",
    "codigo": "AD-556",
    "trilha_id": "trilha-ad-tier0-paw-bloodhound",
    "equipe": "ad",
    "rota": "/ad03/paw-hardening",
    "header_nome": "X-AD03-PAW",
    "flags": [
      "FLAG{cap_556_audit}",
      "FLAG{cap_556_evidencia}",
      "FLAG{cap_556_hardening}"
    ],
    "payload": {
      "cenario_id": "ad-556-paw-workstations",
      "codigo": "AD-556",
      "categoria": "AD",
      "controles_defensivos": [
        "Estação dedicada sem navegador de uso geral",
        "WDAC + BitLocker + Credential Guard",
        "Acesso apenas via jump host autenticado"
      ]
    }
  },
  {
    "ordem": 557,
    "id": "ad-557-bloodhound-defensivo",
    "codigo": "AD-557",
    "trilha_id": "trilha-ad-tier0-paw-bloodhound",
    "equipe": "ad",
    "rota": "/ad03/graph-audit",
    "header_nome": "X-AD03-Graph",
    "flags": [
      "FLAG{cap_557_audit}",
      "FLAG{cap_557_evidencia}",
      "FLAG{cap_557_hardening}"
    ],
    "payload": {
      "cenario_id": "ad-557-bloodhound-defensivo",
      "codigo": "AD-557",
      "categoria": "AD",
      "controles_defensivos": [
        "Revisão periódica de caminhos até Domain Admins",
        "Remover delegações e ACLs órfãs",
        "Priorizar correção de arestas compartilhadas"
      ]
    }
  },
  {
    "ordem": 558,
    "id": "ad-558-entra-connect-hybrid",
    "codigo": "AD-558",
    "trilha_id": "trilha-ad-tier0-paw-bloodhound",
    "equipe": "ad",
    "rota": "/ad03/hybrid-sync",
    "header_nome": "X-AD03-Hybrid",
    "flags": [
      "FLAG{cap_558_audit}",
      "FLAG{cap_558_evidencia}",
      "FLAG{cap_558_hardening}"
    ],
    "payload": {
      "cenario_id": "ad-558-entra-connect-hybrid",
      "codigo": "AD-558",
      "categoria": "AD",
      "controles_defensivos": [
        "Servidor Entra Connect isolado como Tier 0",
        "Desabilitar sincronização de contas admin em nuvem",
        "Alerta para alterações em regras de sync"
      ]
    }
  },
  {
    "ordem": 559,
    "id": "ad-559-krbtgt-forest-recovery",
    "codigo": "AD-559",
    "trilha_id": "trilha-ad-tier0-paw-bloodhound",
    "equipe": "ad",
    "rota": "/ad03/krbtgt-dr",
    "header_nome": "X-AD03-DR",
    "flags": [
      "FLAG{cap_559_audit}",
      "FLAG{cap_559_evidencia}",
      "FLAG{cap_559_hardening}"
    ],
    "payload": {
      "cenario_id": "ad-559-krbtgt-forest-recovery",
      "codigo": "AD-559",
      "categoria": "AD",
      "controles_defensivos": [
        "Rotação dupla respeitando tempo de replicação",
        "Backup offline testado de DCs",
        "Runbook validado de recuperação de floresta"
      ]
    }
  },
  {
    "ordem": 560,
    "id": "ad-560-ad-tier0-boss",
    "codigo": "AD-560",
    "trilha_id": "trilha-ad-tier0-paw-bloodhound",
    "equipe": "ad",
    "rota": "/ad03/ad-boss",
    "header_nome": "X-AD03-Boss",
    "flags": [
      "FLAG{cap_560_audit}",
      "FLAG{cap_560_evidencia}",
      "FLAG{cap_560_hardening}"
    ],
    "payload": {
      "cenario_id": "ad-560-ad-tier0-boss",
      "codigo": "AD-560",
      "categoria": "AD",
      "controles_defensivos": [
        "Fronteiras Tier 0 verificadas",
        "Zero caminhos indiretos para Domain Admin",
        "Plano de Forest Recovery testado"
      ]
    }
  }
]


def construir_rotas_capstone_final() -> tuple[dict[str, tuple[str, str]], dict[str, dict[str, str]]]:
    rotas: dict[str, tuple[str, str]] = {}
    headers: dict[str, dict[str, str]] = {}
    for c in CENARIOS_CAPSTONE_FINAL:
        f1, f2, f3 = c["flags"]
        body = dict(c["payload"])
        body["evidencia_b64"] = _b64(f2)
        body["hardening_hex"] = _hex(f3)
        rotas[c["rota"]] = ("application/json; charset=utf-8", json.dumps(body, ensure_ascii=False, indent=2))
        headers[c["rota"]] = {c["header_nome"]: f1}
    return rotas, headers
