#!/usr/bin/env python3
"""rotas_abrangencia_total.py — 48 rotas sintéticas read-only (ordens 483..530) cobrindo NetSec, Blue 11, Cloud 05, Crypto 04, AI 03, Red 12 e GRC 03."""

from __future__ import annotations
import base64
import json
from typing import Any


def _b64(texto: str) -> str:
    return base64.b64encode(texto.encode("utf-8")).decode("ascii")


def _hex(texto: str) -> str:
    return texto.encode("utf-8").hex()


CENARIOS_ABRANGENCIA_TOTAL: list[dict[str, Any]] = [
  {
    "ordem": 483,
    "id": "netsec-483-vlans-8021x-nac",
    "codigo": "NET-483",
    "trilha_id": "trilha-netsec-perimetro-vpn",
    "equipe": "netsec",
    "rota": "/netsec01/vlans-nac",
    "header_nome": "X-NetSec-VLAN",
    "flags": [
      "FLAG{abr_483_audit}",
      "FLAG{abr_483_evidencia}",
      "FLAG{abr_483_hardening}"
    ],
    "payload": {
      "cenario_id": "netsec-483-vlans-8021x-nac",
      "codigo": "NET-483",
      "categoria": "NETSEC",
      "controles_defensivos": [
        "VLANs isoladas por função",
        "Autenticação IEEE 802.1X (EAP-TLS)",
        "Port Security e shutdown em portas livres"
      ]
    }
  },
  {
    "ordem": 484,
    "id": "netsec-484-nftables-ngfw",
    "codigo": "NET-484",
    "trilha_id": "trilha-netsec-perimetro-vpn",
    "equipe": "netsec",
    "rota": "/netsec01/nftables-ngfw",
    "header_nome": "X-NetSec-Firewall",
    "flags": [
      "FLAG{abr_484_audit}",
      "FLAG{abr_484_evidencia}",
      "FLAG{abr_484_hardening}"
    ],
    "payload": {
      "cenario_id": "netsec-484-nftables-ngfw",
      "codigo": "NET-484",
      "categoria": "NETSEC",
      "controles_defensivos": [
        "policy drop por padrão",
        "ct state established,related",
        "SSH restrito à sub-rede administrativa"
      ],
      "artefato_relacionado": "/artefatos/politica-nftables-wg.conf"
    }
  },
  {
    "ordem": 485,
    "id": "netsec-485-wireguard-ipsec",
    "codigo": "NET-485",
    "trilha_id": "trilha-netsec-perimetro-vpn",
    "equipe": "netsec",
    "rota": "/netsec01/vpn-wireguard",
    "header_nome": "X-NetSec-VPN",
    "flags": [
      "FLAG{abr_485_audit}",
      "FLAG{abr_485_evidencia}",
      "FLAG{abr_485_hardening}"
    ],
    "payload": {
      "cenario_id": "netsec-485-wireguard-ipsec",
      "codigo": "NET-485",
      "categoria": "NETSEC",
      "controles_defensivos": [
        "WireGuard com chaves ED25519/Curve25519",
        "IKEv2 com PFS e rotação de SA",
        "Acesso mínimo via AllowedIPs"
      ],
      "artefato_relacionado": "/artefatos/politica-nftables-wg.conf"
    }
  },
  {
    "ordem": 486,
    "id": "netsec-486-dnssec-doh-dot",
    "codigo": "NET-486",
    "trilha_id": "trilha-netsec-perimetro-vpn",
    "equipe": "netsec",
    "rota": "/netsec01/dnssec-dot",
    "header_nome": "X-NetSec-DNSSEC",
    "flags": [
      "FLAG{abr_486_audit}",
      "FLAG{abr_486_evidencia}",
      "FLAG{abr_486_hardening}"
    ],
    "payload": {
      "cenario_id": "netsec-486-dnssec-doh-dot",
      "codigo": "NET-486",
      "categoria": "NETSEC",
      "controles_defensivos": [
        "Validação DNSSEC no resolver recursivo",
        "Política RPZ contra domínios suspeitos",
        "Egress DNS restrito ao resolver interno"
      ]
    }
  },
  {
    "ordem": 487,
    "id": "netsec-487-ipv6-security",
    "codigo": "NET-487",
    "trilha_id": "trilha-netsec-perimetro-vpn",
    "equipe": "netsec",
    "rota": "/netsec01/ipv6-guard",
    "header_nome": "X-NetSec-IPv6",
    "flags": [
      "FLAG{abr_487_audit}",
      "FLAG{abr_487_evidencia}",
      "FLAG{abr_487_hardening}"
    ],
    "payload": {
      "cenario_id": "netsec-487-ipv6-security",
      "codigo": "NET-487",
      "categoria": "NETSEC",
      "controles_defensivos": [
        "RA-Guard contra roteadores não autorizados",
        "Paridade de ACLs IPv4/IPv6",
        "Desativar IPv6 em interfaces sem uso"
      ]
    }
  },
  {
    "ordem": 488,
    "id": "netsec-488-bgp-campus-boss",
    "codigo": "NET-488",
    "trilha_id": "trilha-netsec-perimetro-vpn",
    "equipe": "netsec",
    "rota": "/netsec01/bgp-dmz-boss",
    "header_nome": "X-NetSec-Boss1",
    "flags": [
      "FLAG{abr_488_audit}",
      "FLAG{abr_488_evidencia}",
      "FLAG{abr_488_hardening}"
    ],
    "payload": {
      "cenario_id": "netsec-488-bgp-campus-boss",
      "codigo": "NET-488",
      "categoria": "NETSEC",
      "controles_defensivos": [
        "RPKI/ROA para validação de origem BGP",
        "Prefix-lists e Max-Prefix",
        "DMZ isolada sem rota direta para bancos"
      ]
    }
  },
  {
    "ordem": 489,
    "id": "netsec-489-wpa3-enterprise",
    "codigo": "NET-489",
    "trilha_id": "trilha-netsec-wireless-voip",
    "equipe": "netsec",
    "rota": "/netsec02/wpa3-8021x",
    "header_nome": "X-NetSec-WPA3",
    "flags": [
      "FLAG{abr_489_audit}",
      "FLAG{abr_489_evidencia}",
      "FLAG{abr_489_hardening}"
    ],
    "payload": {
      "cenario_id": "netsec-489-wpa3-enterprise",
      "codigo": "NET-489",
      "categoria": "NETSEC",
      "controles_defensivos": [
        "WPA3-Enterprise com GCMP-256",
        "PMF (802.11w) obrigatório",
        "Pinning da CA do servidor RADIUS nos clientes"
      ]
    }
  },
  {
    "ordem": 490,
    "id": "netsec-490-ble-proximity",
    "codigo": "NET-490",
    "trilha_id": "trilha-netsec-wireless-voip",
    "equipe": "netsec",
    "rota": "/netsec02/ble-hardening",
    "header_nome": "X-NetSec-BLE",
    "flags": [
      "FLAG{abr_490_audit}",
      "FLAG{abr_490_evidencia}",
      "FLAG{abr_490_hardening}"
    ],
    "payload": {
      "cenario_id": "netsec-490-ble-proximity",
      "codigo": "NET-490",
      "categoria": "NETSEC",
      "controles_defensivos": [
        "LE Secure Connections (ECDH P-256)",
        "Privacy / Resolvable Private Addresses",
        "Autenticação antes de leitura/escrita GATT"
      ]
    }
  },
  {
    "ordem": 491,
    "id": "netsec-491-voip-vlan-pbx",
    "codigo": "NET-491",
    "trilha_id": "trilha-netsec-wireless-voip",
    "equipe": "netsec",
    "rota": "/netsec02/voip-vlan",
    "header_nome": "X-NetSec-VoIP",
    "flags": [
      "FLAG{abr_491_audit}",
      "FLAG{abr_491_evidencia}",
      "FLAG{abr_491_hardening}"
    ],
    "payload": {
      "cenario_id": "netsec-491-voip-vlan-pbx",
      "codigo": "NET-491",
      "categoria": "NETSEC",
      "controles_defensivos": [
        "VLAN de voz separada com QoS",
        "Administração PBX apenas via VPN/LAN interna",
        "Troca de ramais e senhas padrão"
      ]
    }
  },
  {
    "ordem": 492,
    "id": "netsec-492-sip-tls-srtp",
    "codigo": "NET-492",
    "trilha_id": "trilha-netsec-wireless-voip",
    "equipe": "netsec",
    "rota": "/netsec02/sip-srtp",
    "header_nome": "X-NetSec-SIP",
    "flags": [
      "FLAG{abr_492_audit}",
      "FLAG{abr_492_evidencia}",
      "FLAG{abr_492_hardening}"
    ],
    "payload": {
      "cenario_id": "netsec-492-sip-tls-srtp",
      "codigo": "NET-492",
      "categoria": "NETSEC",
      "controles_defensivos": [
        "Sinalização SIP sobre TLS (porta 5061)",
        "Mídia criptografada com SRTP",
        "Rejeitar métodos SIP não utilizados"
      ]
    }
  },
  {
    "ordem": 493,
    "id": "netsec-493-antifraude-telecom",
    "codigo": "NET-493",
    "trilha_id": "trilha-netsec-wireless-voip",
    "equipe": "netsec",
    "rota": "/netsec02/telecom-fraud",
    "header_nome": "X-NetSec-Telecom",
    "flags": [
      "FLAG{abr_493_audit}",
      "FLAG{abr_493_evidencia}",
      "FLAG{abr_493_hardening}"
    ],
    "payload": {
      "cenario_id": "netsec-493-antifraude-telecom",
      "codigo": "NET-493",
      "categoria": "NETSEC",
      "controles_defensivos": [
        "Allowlist de DDD/DDI por perfil de ramal",
        "Limite automático de chamadas simultâneas",
        "Alerta SOC para picos anômalos de CDR"
      ]
    }
  },
  {
    "ordem": 494,
    "id": "netsec-494-rede-resiliente-boss",
    "codigo": "NET-494",
    "trilha_id": "trilha-netsec-wireless-voip",
    "equipe": "netsec",
    "rota": "/netsec02/netsec-boss",
    "header_nome": "X-NetSec-Boss2",
    "flags": [
      "FLAG{abr_494_audit}",
      "FLAG{abr_494_evidencia}",
      "FLAG{abr_494_hardening}"
    ],
    "payload": {
      "cenario_id": "netsec-494-rede-resiliente-boss",
      "codigo": "NET-494",
      "categoria": "NETSEC",
      "controles_defensivos": [
        "EAP-TLS + PMF em todo o campus",
        "SIP-TLS + SRTP obrigatórios",
        "Monitoramento contínuo de CDR e RADIUS"
      ]
    }
  },
  {
    "ordem": 495,
    "id": "blue-495-kql-sentinel",
    "codigo": "BLUE-495",
    "trilha_id": "trilha-blue-kql-hardening",
    "equipe": "blue",
    "rota": "/blue11/kql-sentinel",
    "header_nome": "X-Blue11-KQL",
    "flags": [
      "FLAG{abr_495_audit}",
      "FLAG{abr_495_evidencia}",
      "FLAG{abr_495_hardening}"
    ],
    "payload": {
      "cenario_id": "blue-495-kql-sentinel",
      "codigo": "BLUE-495",
      "categoria": "BLUE",
      "controles_defensivos": [
        "Uso de bin() para janelas temporais",
        "Filtro por ResultType e IPAddress",
        "Alertas com baixa taxa de falsos positivos"
      ],
      "artefato_relacionado": "/artefatos/consultas-kql-spl.txt"
    }
  },
  {
    "ordem": 496,
    "id": "blue-496-spl-splunk",
    "codigo": "BLUE-496",
    "trilha_id": "trilha-blue-kql-hardening",
    "equipe": "blue",
    "rota": "/blue11/spl-splunk",
    "header_nome": "X-Blue11-SPL",
    "flags": [
      "FLAG{abr_496_audit}",
      "FLAG{abr_496_evidencia}",
      "FLAG{abr_496_hardening}"
    ],
    "payload": {
      "cenario_id": "blue-496-spl-splunk",
      "codigo": "BLUE-496",
      "categoria": "BLUE",
      "controles_defensivos": [
        "Especificar sempre index e janela de tempo",
        "Agrupar por host, ServiceName e ImagePath",
        "Correlacionar com baseline de software"
      ],
      "artefato_relacionado": "/artefatos/consultas-kql-spl.txt"
    }
  },
  {
    "ordem": 497,
    "id": "blue-497-opentelemetry-wazuh",
    "codigo": "BLUE-497",
    "trilha_id": "trilha-blue-kql-hardening",
    "equipe": "blue",
    "rota": "/blue11/otel-wazuh",
    "header_nome": "X-Blue11-Wazuh",
    "flags": [
      "FLAG{abr_497_audit}",
      "FLAG{abr_497_evidencia}",
      "FLAG{abr_497_hardening}"
    ],
    "payload": {
      "cenario_id": "blue-497-opentelemetry-wazuh",
      "codigo": "BLUE-497",
      "categoria": "BLUE",
      "controles_defensivos": [
        "Logs estruturados em JSON com trace_id",
        "Redação de tokens e PII no collector",
        "FIM em /etc e binários críticos"
      ]
    }
  },
  {
    "ordem": 498,
    "id": "blue-498-sysmon-xml-tuning",
    "codigo": "BLUE-498",
    "trilha_id": "trilha-blue-kql-hardening",
    "equipe": "blue",
    "rota": "/blue11/sysmon-xml",
    "header_nome": "X-Blue11-Sysmon",
    "flags": [
      "FLAG{abr_498_audit}",
      "FLAG{abr_498_evidencia}",
      "FLAG{abr_498_hardening}"
    ],
    "payload": {
      "cenario_id": "blue-498-sysmon-xml-tuning",
      "codigo": "BLUE-498",
      "categoria": "BLUE",
      "controles_defensivos": [
        "Event ID 1 (ProcessCreate) com hashes SHA-256",
        "ParentImage suspeito (WINWORD -> PowerShell)",
        "Exclusões estreitas para processos assinados"
      ],
      "artefato_relacionado": "/artefatos/sysmon-baseline.xml"
    }
  },
  {
    "ordem": 499,
    "id": "blue-499-windows-gpo-wdac",
    "codigo": "BLUE-499",
    "trilha_id": "trilha-blue-kql-hardening",
    "equipe": "blue",
    "rota": "/blue11/win-wdac",
    "header_nome": "X-Blue11-WDAC",
    "flags": [
      "FLAG{abr_499_audit}",
      "FLAG{abr_499_evidencia}",
      "FLAG{abr_499_hardening}"
    ],
    "payload": {
      "cenario_id": "blue-499-windows-gpo-wdac",
      "codigo": "BLUE-499",
      "categoria": "BLUE",
      "controles_defensivos": [
        "Allowlist de execução via WDAC/AppLocker",
        "PowerShell Script Block Logging (4104)",
        "LAPS para senhas locais únicas"
      ]
    }
  },
  {
    "ordem": 500,
    "id": "blue-500-linux-mac-ebpf-boss",
    "codigo": "BLUE-500",
    "trilha_id": "trilha-blue-kql-hardening",
    "equipe": "blue",
    "rota": "/blue11/mac-ebpf-boss",
    "header_nome": "X-Blue11-Boss",
    "flags": [
      "FLAG{abr_500_audit}",
      "FLAG{abr_500_evidencia}",
      "FLAG{abr_500_hardening}"
    ],
    "payload": {
      "cenario_id": "blue-500-linux-mac-ebpf-boss",
      "codigo": "BLUE-500",
      "categoria": "BLUE",
      "controles_defensivos": [
        "SELinux enforcing ou AppArmor enforce",
        "Alertas eBPF para execuções anômalas em containers",
        "Baseline Sysmon + WDAC documentado"
      ]
    }
  },
  {
    "ordem": 501,
    "id": "cloud-501-azure-entra-ca",
    "codigo": "CLOUD-501",
    "trilha_id": "trilha-cloud-multicloud-azure-gcp",
    "equipe": "cloud",
    "rota": "/cloud05/azure-entra",
    "header_nome": "X-Cloud05-Entra",
    "flags": [
      "FLAG{abr_501_audit}",
      "FLAG{abr_501_evidencia}",
      "FLAG{abr_501_hardening}"
    ],
    "payload": {
      "cenario_id": "cloud-501-azure-entra-ca",
      "codigo": "CLOUD-501",
      "categoria": "CLOUD",
      "controles_defensivos": [
        "MFA obrigatório para funções privilegiadas",
        "Bloqueio de protocolos legados",
        "PIM (Just-In-Time) em vez de admins permanentes"
      ],
      "artefato_relacionado": "/artefatos/azure-entra-policy.json"
    }
  },
  {
    "ordem": 502,
    "id": "cloud-502-azure-nsg-privatelink",
    "codigo": "CLOUD-502",
    "trilha_id": "trilha-cloud-multicloud-azure-gcp",
    "equipe": "cloud",
    "rota": "/cloud05/azure-nsg",
    "header_nome": "X-Cloud05-NSG",
    "flags": [
      "FLAG{abr_502_audit}",
      "FLAG{abr_502_evidencia}",
      "FLAG{abr_502_hardening}"
    ],
    "payload": {
      "cenario_id": "cloud-502-azure-nsg-privatelink",
      "codigo": "CLOUD-502",
      "categoria": "CLOUD",
      "controles_defensivos": [
        "Desabilitar acesso público em Storage/SQL",
        "NSGs sem 0.0.0.0/0 em portas administrativas",
        "Azure Bastion em vez de RDP/SSH público"
      ]
    }
  },
  {
    "ordem": 503,
    "id": "cloud-503-gcp-iam-orgpolicy",
    "codigo": "CLOUD-503",
    "trilha_id": "trilha-cloud-multicloud-azure-gcp",
    "equipe": "cloud",
    "rota": "/cloud05/gcp-iam",
    "header_nome": "X-Cloud05-GCP",
    "flags": [
      "FLAG{abr_503_audit}",
      "FLAG{abr_503_evidencia}",
      "FLAG{abr_503_hardening}"
    ],
    "payload": {
      "cenario_id": "cloud-503-gcp-iam-orgpolicy",
      "codigo": "CLOUD-503",
      "categoria": "CLOUD",
      "controles_defensivos": [
        "Desabilitar criação de chaves estáticas via Org Policy",
        "Menor privilégio (evitar roles/owner)",
        "Uniform Bucket-Level Access no Cloud Storage"
      ]
    }
  },
  {
    "ordem": 504,
    "id": "cloud-504-gcp-wif-oidc",
    "codigo": "CLOUD-504",
    "trilha_id": "trilha-cloud-multicloud-azure-gcp",
    "equipe": "cloud",
    "rota": "/cloud05/gcp-wif",
    "header_nome": "X-Cloud05-WIF",
    "flags": [
      "FLAG{abr_504_audit}",
      "FLAG{abr_504_evidencia}",
      "FLAG{abr_504_hardening}"
    ],
    "payload": {
      "cenario_id": "cloud-504-gcp-wif-oidc",
      "codigo": "CLOUD-504",
      "categoria": "CLOUD",
      "controles_defensivos": [
        "Tokens OIDC de curta duração",
        "Restrição por repositório/branch no trust policy",
        "Zero service account keys no Git"
      ]
    }
  },
  {
    "ordem": 505,
    "id": "cloud-505-multicloud-cspm",
    "codigo": "CLOUD-505",
    "trilha_id": "trilha-cloud-multicloud-azure-gcp",
    "equipe": "cloud",
    "rota": "/cloud05/cspm-posture",
    "header_nome": "X-Cloud05-CSPM",
    "flags": [
      "FLAG{abr_505_audit}",
      "FLAG{abr_505_evidencia}",
      "FLAG{abr_505_hardening}"
    ],
    "payload": {
      "cenario_id": "cloud-505-multicloud-cspm",
      "codigo": "CLOUD-505",
      "categoria": "CLOUD",
      "controles_defensivos": [
        "Regras contínuas CIS Benchmark multi-cloud",
        "Alerta em tempo real para políticas públicas",
        "Tagging obrigatório de dono e criticidade"
      ]
    }
  },
  {
    "ordem": 506,
    "id": "cloud-506-multicloud-boss",
    "codigo": "CLOUD-506",
    "trilha_id": "trilha-cloud-multicloud-azure-gcp",
    "equipe": "cloud",
    "rota": "/cloud05/multicloud-boss",
    "header_nome": "X-Cloud05-Boss",
    "flags": [
      "FLAG{abr_506_audit}",
      "FLAG{abr_506_evidencia}",
      "FLAG{abr_506_hardening}"
    ],
    "payload": {
      "cenario_id": "cloud-506-multicloud-boss",
      "codigo": "CLOUD-506",
      "categoria": "CLOUD",
      "controles_defensivos": [
        "PIM + Conditional Access no Entra ID",
        "WIF sem chaves fixas no GCP",
        "Remediação automatizada de drift"
      ]
    }
  },
  {
    "ordem": 507,
    "id": "crypto-507-ca-hierarquia",
    "codigo": "CRYPTO-507",
    "trilha_id": "trilha-crypto-pki-pqc",
    "equipe": "crypto",
    "rota": "/crypto04/ca-hierarquia",
    "header_nome": "X-Crypto04-CA",
    "flags": [
      "FLAG{abr_507_audit}",
      "FLAG{abr_507_evidencia}",
      "FLAG{abr_507_hardening}"
    ],
    "payload": {
      "cenario_id": "crypto-507-ca-hierarquia",
      "codigo": "CRYPTO-507",
      "categoria": "CRYPTO",
      "controles_defensivos": [
        "Root CA desconectada da rede (offline)",
        "Pathlen e Name Constraints em intermediárias",
        "Política CPS/CP documentada"
      ]
    }
  },
  {
    "ordem": 508,
    "id": "crypto-508-ocsp-crl-ct",
    "codigo": "CRYPTO-508",
    "trilha_id": "trilha-crypto-pki-pqc",
    "equipe": "crypto",
    "rota": "/crypto04/ocsp-ct",
    "header_nome": "X-Crypto04-Rev",
    "flags": [
      "FLAG{abr_508_audit}",
      "FLAG{abr_508_evidencia}",
      "FLAG{abr_508_hardening}"
    ],
    "payload": {
      "cenario_id": "crypto-508-ocsp-crl-ct",
      "codigo": "CRYPTO-508",
      "categoria": "CRYPTO",
      "controles_defensivos": [
        "OCSP Stapling ativo no servidor TLS",
        "Monitoramento de CT Logs contra emissões indevidas",
        "Certificados de vida curta (<= 90 dias)"
      ]
    }
  },
  {
    "ordem": 509,
    "id": "crypto-509-mtls-acme",
    "codigo": "CRYPTO-509",
    "trilha_id": "trilha-crypto-pki-pqc",
    "equipe": "crypto",
    "rota": "/crypto04/mtls-acme",
    "header_nome": "X-Crypto04-mTLS",
    "flags": [
      "FLAG{abr_509_audit}",
      "FLAG{abr_509_evidencia}",
      "FLAG{abr_509_hardening}"
    ],
    "payload": {
      "cenario_id": "crypto-509-mtls-acme",
      "codigo": "CRYPTO-509",
      "categoria": "CRYPTO",
      "controles_defensivos": [
        "Validação bidirecional de certificados (mTLS)",
        "Automação ACME com rotação periódica",
        "Alertas prévios de expiração (30d/7d)"
      ]
    }
  },
  {
    "ordem": 510,
    "id": "crypto-510-hsm-kms-lifecycle",
    "codigo": "CRYPTO-510",
    "trilha_id": "trilha-crypto-pki-pqc",
    "equipe": "crypto",
    "rota": "/crypto04/hsm-kms",
    "header_nome": "X-Crypto04-HSM",
    "flags": [
      "FLAG{abr_510_audit}",
      "FLAG{abr_510_evidencia}",
      "FLAG{abr_510_hardening}"
    ],
    "payload": {
      "cenario_id": "crypto-510-hsm-kms-lifecycle",
      "codigo": "CRYPTO-510",
      "categoria": "CRYPTO",
      "controles_defensivos": [
        "Chaves não exportáveis em HSM FIPS 140-3",
        "Envelope encryption (DEK/KEK)",
        "Quórum para operações críticas de chave"
      ]
    }
  },
  {
    "ordem": 511,
    "id": "crypto-511-pqc-mlkem-mldsa",
    "codigo": "CRYPTO-511",
    "trilha_id": "trilha-crypto-pki-pqc",
    "equipe": "crypto",
    "rota": "/crypto04/pqc-fips",
    "header_nome": "X-Crypto04-PQC",
    "flags": [
      "FLAG{abr_511_audit}",
      "FLAG{abr_511_evidencia}",
      "FLAG{abr_511_hardening}"
    ],
    "payload": {
      "cenario_id": "crypto-511-pqc-mlkem-mldsa",
      "codigo": "CRYPTO-511",
      "categoria": "CRYPTO",
      "controles_defensivos": [
        "ML-KEM-768 (FIPS 203) para troca de chaves híbrida",
        "ML-DSA-65 (FIPS 204) para assinaturas",
        "Inventário CBOM (Cryptographic Bill of Materials)"
      ],
      "artefato_relacionado": "/artefatos/pki-pqc-manifest.json"
    }
  },
  {
    "ordem": 512,
    "id": "crypto-512-crypto-agility-boss",
    "codigo": "CRYPTO-512",
    "trilha_id": "trilha-crypto-pki-pqc",
    "equipe": "crypto",
    "rota": "/crypto04/pqc-boss",
    "header_nome": "X-Crypto04-Boss",
    "flags": [
      "FLAG{abr_512_audit}",
      "FLAG{abr_512_evidencia}",
      "FLAG{abr_512_hardening}"
    ],
    "payload": {
      "cenario_id": "crypto-512-crypto-agility-boss",
      "codigo": "CRYPTO-512",
      "categoria": "CRYPTO",
      "controles_defensivos": [
        "Abstração de algoritmos (crypto-agility)",
        "Modo híbrido X25519+ML-KEM",
        "Rotação automática sem downtime"
      ],
      "artefato_relacionado": "/artefatos/pki-pqc-manifest.json"
    }
  },
  {
    "ordem": 513,
    "id": "ai-513-mitre-atlas",
    "codigo": "AI-513",
    "trilha_id": "trilha-ai-rag-atlas-mcp",
    "equipe": "ai",
    "rota": "/ai03/mitre-atlas",
    "header_nome": "X-AI03-ATLAS",
    "flags": [
      "FLAG{abr_513_audit}",
      "FLAG{abr_513_evidencia}",
      "FLAG{abr_513_hardening}"
    ],
    "payload": {
      "cenario_id": "ai-513-mitre-atlas",
      "codigo": "AI-513",
      "categoria": "AI",
      "controles_defensivos": [
        "Mapeamento de ativos (pesos, datasets, prompts)",
        "Classificação de ataques via MITRE ATLAS",
        "Controles por estágio do pipeline ML"
      ]
    }
  },
  {
    "ordem": 514,
    "id": "ai-514-rag-chunking-hygiene",
    "codigo": "AI-514",
    "trilha_id": "trilha-ai-rag-atlas-mcp",
    "equipe": "ai",
    "rota": "/ai03/rag-hygiene",
    "header_nome": "X-AI03-RAG",
    "flags": [
      "FLAG{abr_514_audit}",
      "FLAG{abr_514_evidencia}",
      "FLAG{abr_514_hardening}"
    ],
    "payload": {
      "cenario_id": "ai-514-rag-chunking-hygiene",
      "codigo": "AI-514",
      "categoria": "AI",
      "controles_defensivos": [
        "Marcar documentos externos como dados não confiáveis",
        "Validar procedência antes da indexação",
        "Citar fonte e confiança em cada resposta"
      ]
    }
  },
  {
    "ordem": 515,
    "id": "ai-515-vectordb-acl-pii",
    "codigo": "AI-515",
    "trilha_id": "trilha-ai-rag-atlas-mcp",
    "equipe": "ai",
    "rota": "/ai03/vectordb-acl",
    "header_nome": "X-AI03-Vector",
    "flags": [
      "FLAG{abr_515_audit}",
      "FLAG{abr_515_evidencia}",
      "FLAG{abr_515_hardening}"
    ],
    "payload": {
      "cenario_id": "ai-515-vectordb-acl-pii",
      "codigo": "AI-515",
      "categoria": "AI",
      "controles_defensivos": [
        "Filtro obrigatório de ACL/tenant antes do top-k",
        "Redação de PII antes de gerar embeddings",
        "Autenticação e TLS no banco vetorial"
      ],
      "artefato_relacionado": "/artefatos/rag-corpus-audit.jsonl"
    }
  },
  {
    "ordem": 516,
    "id": "ai-516-mcp-tool-security",
    "codigo": "AI-516",
    "trilha_id": "trilha-ai-rag-atlas-mcp",
    "equipe": "ai",
    "rota": "/ai03/mcp-security",
    "header_nome": "X-AI03-MCP",
    "flags": [
      "FLAG{abr_516_audit}",
      "FLAG{abr_516_evidencia}",
      "FLAG{abr_516_hardening}"
    ],
    "payload": {
      "cenario_id": "ai-516-mcp-tool-security",
      "codigo": "AI-516",
      "categoria": "AI",
      "controles_defensivos": [
        "Escopo mínimo e tokens curtos por ferramenta MCP",
        "Validação de schema JSON nos argumentos",
        "Aprovação humana para ações destrutivas ou externas"
      ]
    }
  },
  {
    "ordem": 517,
    "id": "ai-517-guardrails-eval",
    "codigo": "AI-517",
    "trilha_id": "trilha-ai-rag-atlas-mcp",
    "equipe": "ai",
    "rota": "/ai03/guardrails-eval",
    "header_nome": "X-AI03-Eval",
    "flags": [
      "FLAG{abr_517_audit}",
      "FLAG{abr_517_evidencia}",
      "FLAG{abr_517_hardening}"
    ],
    "payload": {
      "cenario_id": "ai-517-guardrails-eval",
      "codigo": "AI-517",
      "categoria": "AI",
      "controles_defensivos": [
        "Bateria automatizada pré-release no CI",
        "Métricas separadas de falso bloqueio vs falha",
        "Monitoramento de deriva de comportamento"
      ]
    }
  },
  {
    "ordem": 518,
    "id": "ai-518-ia-auditada-boss",
    "codigo": "AI-518",
    "trilha_id": "trilha-ai-rag-atlas-mcp",
    "equipe": "ai",
    "rota": "/ai03/ai-atlas-boss",
    "header_nome": "X-AI03-Boss",
    "flags": [
      "FLAG{abr_518_audit}",
      "FLAG{abr_518_evidencia}",
      "FLAG{abr_518_hardening}"
    ],
    "payload": {
      "cenario_id": "ai-518-ia-auditada-boss",
      "codigo": "AI-518",
      "categoria": "AI",
      "controles_defensivos": [
        "ACL multi-tenant garantida na camada de recuperação",
        "Human-in-the-loop em ferramentas críticas",
        "Auditoria imutável sem gravar segredos"
      ],
      "artefato_relacionado": "/artefatos/rag-corpus-audit.jsonl"
    }
  },
  {
    "ordem": 519,
    "id": "red-519-websockets-postmessage",
    "codigo": "RED-519",
    "trilha_id": "trilha-red-clientside-codereview",
    "equipe": "red",
    "rota": "/red12/ws-postmessage",
    "header_nome": "X-Red12-Client",
    "flags": [
      "FLAG{abr_519_audit}",
      "FLAG{abr_519_evidencia}",
      "FLAG{abr_519_hardening}"
    ],
    "payload": {
      "cenario_id": "red-519-websockets-postmessage",
      "codigo": "RED-519",
      "categoria": "RED",
      "controles_defensivos": [
        "Checagem exata de event.origin (sem substring)",
        "Validação de Origin + sessão no upgrade WebSocket",
        "Nunca usar targetOrigin '*' em mensagens sensíveis"
      ]
    }
  },
  {
    "ordem": 520,
    "id": "red-520-csrf-samesite-oauth",
    "codigo": "RED-520",
    "trilha_id": "trilha-red-clientside-codereview",
    "equipe": "red",
    "rota": "/red12/csrf-samesite",
    "header_nome": "X-Red12-CSRF",
    "flags": [
      "FLAG{abr_520_audit}",
      "FLAG{abr_520_evidencia}",
      "FLAG{abr_520_hardening}"
    ],
    "payload": {
      "cenario_id": "red-520-csrf-samesite-oauth",
      "codigo": "RED-520",
      "categoria": "RED",
      "controles_defensivos": [
        "SameSite=Lax/Strict + HttpOnly + Secure",
        "Token anti-CSRF em operações de mudança de estado",
        "Validação estrita de redirect_uri e state"
      ]
    }
  },
  {
    "ordem": 521,
    "id": "red-521-web-cache-hardening",
    "codigo": "RED-521",
    "trilha_id": "trilha-red-clientside-codereview",
    "equipe": "red",
    "rota": "/red12/cache-hardening",
    "header_nome": "X-Red12-Cache",
    "flags": [
      "FLAG{abr_521_audit}",
      "FLAG{abr_521_evidencia}",
      "FLAG{abr_521_hardening}"
    ],
    "payload": {
      "cenario_id": "red-521-web-cache-hardening",
      "codigo": "RED-521",
      "categoria": "RED",
      "controles_defensivos": [
        "Cache-Control: no-store em respostas autenticadas",
        "Chave de cache restrita a parâmetros normalizados",
        "Ignorar headers não confiáveis na geração de links"
      ]
    }
  },
  {
    "ordem": 522,
    "id": "red-522-codereview-js-go",
    "codigo": "RED-522",
    "trilha_id": "trilha-red-clientside-codereview",
    "equipe": "red",
    "rota": "/red12/review-js-go",
    "header_nome": "X-Red12-JSGo",
    "flags": [
      "FLAG{abr_522_audit}",
      "FLAG{abr_522_evidencia}",
      "FLAG{abr_522_hardening}"
    ],
    "payload": {
      "cenario_id": "red-522-codereview-js-go",
      "codigo": "RED-522",
      "categoria": "RED",
      "controles_defensivos": [
        "Preferir textContent/templates escapados a innerHTML",
        "Usar ReadHeaderTimeout e validação de path em Go",
        "Usar Object.create(null)/Map para chaves dinâmicas"
      ]
    }
  },
  {
    "ordem": 523,
    "id": "red-523-codereview-java-rust",
    "codigo": "RED-523",
    "trilha_id": "trilha-red-clientside-codereview",
    "equipe": "red",
    "rota": "/red12/review-java-rust",
    "header_nome": "X-Red12-JavaRust",
    "flags": [
      "FLAG{abr_523_audit}",
      "FLAG{abr_523_evidencia}",
      "FLAG{abr_523_hardening}"
    ],
    "payload": {
      "cenario_id": "red-523-codereview-java-rust",
      "codigo": "RED-523",
      "categoria": "RED",
      "controles_defensivos": [
        "Desabilitar DTD/entidades externas em parsers XML",
        "Usar allowlist em desserialização",
        "Minimizar e auditar blocos unsafe em Rust/C++"
      ]
    }
  },
  {
    "ordem": 524,
    "id": "red-524-appsec-review-boss",
    "codigo": "RED-524",
    "trilha_id": "trilha-red-clientside-codereview",
    "equipe": "red",
    "rota": "/red12/appsec-boss",
    "header_nome": "X-Red12-Boss",
    "flags": [
      "FLAG{abr_524_audit}",
      "FLAG{abr_524_evidencia}",
      "FLAG{abr_524_hardening}"
    ],
    "payload": {
      "cenario_id": "red-524-appsec-review-boss",
      "codigo": "RED-524",
      "categoria": "RED",
      "controles_defensivos": [
        "Validação explícita de Origin e SameSite",
        "Parsers seguros e consultas parametrizadas",
        "Análise estática SAST integrada ao PR"
      ]
    }
  },
  {
    "ordem": 525,
    "id": "grc-525-cadeia-custodia",
    "codigo": "GRC-525",
    "trilha_id": "trilha-grc-crise-forense-legal",
    "equipe": "grc",
    "rota": "/grc03/cadeia-custodia",
    "header_nome": "X-GRC03-Custodia",
    "flags": [
      "FLAG{abr_525_audit}",
      "FLAG{abr_525_evidencia}",
      "FLAG{abr_525_hardening}"
    ],
    "payload": {
      "cenario_id": "grc-525-cadeia-custodia",
      "codigo": "GRC-525",
      "categoria": "GRC",
      "controles_defensivos": [
        "Hash SHA-256 calculado no ato da coleta",
        "Trabalhar sempre em cópia (evidência original lacrada)",
        "Registro contínuo de transferências"
      ],
      "artefato_relacionado": "/artefatos/incidente-laudo-custodia.txt"
    }
  },
  {
    "ordem": 526,
    "id": "grc-526-playbook-ransomware",
    "codigo": "GRC-526",
    "trilha_id": "trilha-grc-crise-forense-legal",
    "equipe": "grc",
    "rota": "/grc03/ransomware-playbook",
    "header_nome": "X-GRC03-Playbook",
    "flags": [
      "FLAG{abr_526_audit}",
      "FLAG{abr_526_evidencia}",
      "FLAG{abr_526_hardening}"
    ],
    "payload": {
      "cenario_id": "grc-526-playbook-ransomware",
      "codigo": "GRC-526",
      "categoria": "GRC",
      "controles_defensivos": [
        "Contenção imediata preservando evidências em RAM",
        "Canal de comunicação fora da banda (out-of-band)",
        "Matriz clara de decisão executiva"
      ]
    }
  },
  {
    "ordem": 527,
    "id": "grc-527-notificacao-anpd-72h",
    "codigo": "GRC-527",
    "trilha_id": "trilha-grc-crise-forense-legal",
    "equipe": "grc",
    "rota": "/grc03/anpd-lgpd",
    "header_nome": "X-GRC03-ANPD",
    "flags": [
      "FLAG{abr_527_audit}",
      "FLAG{abr_527_evidencia}",
      "FLAG{abr_527_hardening}"
    ],
    "payload": {
      "cenario_id": "grc-527-notificacao-anpd-72h",
      "codigo": "GRC-527",
      "categoria": "GRC",
      "controles_defensivos": [
        "Classificação de dados pessoais afetados",
        "Registro formal de decisões do DPO/Jurídico",
        "Comunicação objetiva aos titulares afetados"
      ],
      "artefato_relacionado": "/artefatos/incidente-laudo-custodia.txt"
    }
  },
  {
    "ordem": 528,
    "id": "grc-528-comunicacao-executiva",
    "codigo": "GRC-528",
    "trilha_id": "trilha-grc-crise-forense-legal",
    "equipe": "grc",
    "rota": "/grc03/comunicacao-crise",
    "header_nome": "X-GRC03-Comms",
    "flags": [
      "FLAG{abr_528_audit}",
      "FLAG{abr_528_evidencia}",
      "FLAG{abr_528_hardening}"
    ],
    "payload": {
      "cenario_id": "grc-528-comunicacao-executiva",
      "codigo": "GRC-528",
      "categoria": "GRC",
      "controles_defensivos": [
        "Briefing BLUF com fatos confirmados vs hipóteses",
        "Porta-voz único aprovado pela diretoria",
        "Cadência fixa de atualização (ex.: a cada 2h)"
      ]
    }
  },
  {
    "ordem": 529,
    "id": "grc-529-backups-imutaveis",
    "codigo": "GRC-529",
    "trilha_id": "trilha-grc-crise-forense-legal",
    "equipe": "grc",
    "rota": "/grc03/backup-imutavel",
    "header_nome": "X-GRC03-Backup",
    "flags": [
      "FLAG{abr_529_audit}",
      "FLAG{abr_529_evidencia}",
      "FLAG{abr_529_hardening}"
    ],
    "payload": {
      "cenario_id": "grc-529-backups-imutaveis",
      "codigo": "GRC-529",
      "categoria": "GRC",
      "controles_defensivos": [
        "Regra 3-2-1-1-0 com 1 cópia imutável/offline",
        "Restore testado regularmente com cálculo de RTO",
        "Varredura antes da reconexão em produção"
      ]
    }
  },
  {
    "ordem": 530,
    "id": "grc-530-mesa-crise-boss",
    "codigo": "GRC-530",
    "trilha_id": "trilha-grc-crise-forense-legal",
    "equipe": "grc",
    "rota": "/grc03/crise-boss",
    "header_nome": "X-GRC03-Boss",
    "flags": [
      "FLAG{abr_530_audit}",
      "FLAG{abr_530_evidencia}",
      "FLAG{abr_530_hardening}"
    ],
    "payload": {
      "cenario_id": "grc-530-mesa-crise-boss",
      "codigo": "GRC-530",
      "categoria": "GRC",
      "controles_defensivos": [
        "Laudo pericial íntegro com SHA-256",
        "Conformidade LGPD/ANPD documentada",
        "Post-mortem blameless com donos e prazos"
      ],
      "artefato_relacionado": "/artefatos/incidente-laudo-custodia.txt"
    }
  }
]


def construir_rotas_abrangencia_total() -> tuple[dict[str, tuple[str, str]], dict[str, dict[str, str]]]:
    rotas: dict[str, tuple[str, str]] = {}
    headers: dict[str, dict[str, str]] = {}
    for c in CENARIOS_ABRANGENCIA_TOTAL:
        f1, f2, f3 = c["flags"]
        body = dict(c["payload"])
        body["evidencia_b64"] = _b64(f2)
        body["hardening_hex"] = _hex(f3)
        rotas[c["rota"]] = ("application/json; charset=utf-8", json.dumps(body, ensure_ascii=False, indent=2))
        headers[c["rota"]] = {c["header_nome"]: f1}
    return rotas, headers
