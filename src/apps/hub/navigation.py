"""Task-based workspace navigation, independent of commercial module names."""

from __future__ import annotations

from typing import Any

from django.urls import reverse

from apps.hub.services import backup_managed_source


def _procuracao_mode(context: Any) -> bool:
    """True for an office that collects NFS-e by procuração (D-304); legacy offices: False."""

    request = context["request"]
    cached = getattr(request, "_hub_procuracao_mode", None)
    if cached is not None:
        return bool(cached)
    office = context.get("office")
    value = False
    if office is not None:
        from apps.hub.office_certificate import uses_procuracao

        value = uses_procuracao(office)
    request._hub_procuracao_mode = value
    return value


def _reconciliation_link(context: Any, link: Any) -> dict[str, Any]:
    """D-528: no uso direto, a conciliação por empresa e competência é a tela principal."""

    from apps.hub.direct_use import direct_use_enabled

    label, description = "Conciliação bancária", "Conferir extratos OFX com o Domínio"
    if direct_use_enabled(context.get("office")):
        routes = (
            "reconciliation",
            "reconciliation-month",
            "reconciliation-month-depara",
            "reconciliation-source-review",
        )
        item = link(
            label, "hub:reconciliation-portfolio", "Por empresa e competência", routes=routes
        )
    else:
        item = link(label, "hub:reconciliation", description)
    return dict(item)


def workspace_navigation(context: Any) -> list[dict[str, Any]]:
    request = context["request"]
    route = request.resolver_match.url_name if request.resolver_match else ""
    codes = {module.code for module in context.get("enabled_modules", [])}
    nfse_only = context.get("is_nfse_only_subscription") is True
    membership = context.get("membership")

    def link(
        label: str,
        name: str,
        description: str = "",
        *,
        routes: tuple[str, ...] = (),
        fragment: str = "",
    ) -> dict[str, Any]:
        return {
            "label": label,
            "url": reverse(name) + fragment,
            "description": description,
            "active": route in (name.split(":")[-1], *routes) and not fragment,
        }

    groups: list[dict[str, Any]] = []

    def group(key: str, label: str, links: list[dict[str, Any]]) -> None:
        if links:
            groups.append(
                {
                    "key": key,
                    "label": label,
                    "links": links,
                    "active": any(item["active"] for item in links),
                }
            )

    group(
        "operations",
        "Operação",
        [
            link(
                "Atividades",
                "hub:activities",
                "Prazos, evidências e fechamentos da sua carteira",
                routes=("activity-detail",),
            )
        ]
        if codes and not nfse_only
        else [],
    )

    group(
        "registry",
        "Cadastros",
        [
            link(
                "Empresas",
                "hub:companies",
                "Carteira e dados de cada empresa",
                routes=("company-detail",),
            ),
            link("Procurações", "hub:procuracoes", "e-CNPJ do escritório e procuração por empresa")
            if _procuracao_mode(context)
            else link("Certificados", "hub:certificates", "Validade e acesso por empresa"),
        ],
    )
    fiscal = []
    if "nfse" in codes:
        fiscal.append(
            link(
                "NFS-e",
                "hub:nfse-center",
                "Notas, revisões e coleta automática",
                routes=("reviews", "review-detail"),
            )
        )
    if "guides" in codes:
        fiscal.append(
            link(
                "Guias e DCTFWeb",
                "hub:guides",
                "Apurações, documentos e vencimentos",
                routes=("guide-detail", "dctfweb-consult", "dctfweb-bulk-consult"),
            )
        )
    if "integra" in codes:
        fiscal.extend(
            [
                link(
                    "Caixa DTE",
                    "hub:dte-center",
                    "Abrir mensagens, prazos e consultas por empresa",
                    routes=("dte-message-detail",),
                ),
                link("Parcelamentos", "hub:parcelamentos", "Acordos, parcelas e guias"),
                link(
                    "Central Integra Contador",
                    "hub:integra",
                    "Escolher outra rotina da Receita: DTE, parcelamentos ou DCTFWeb",
                ),
            ]
        )
    if "reform" in codes:
        fiscal.append(link("Reforma tributária", "hub:reform", "Publicações e mudanças fiscais"))
    if "crosscheck" in codes:
        fiscal.append(
            link(
                "Contraprova",
                "crosscheck:index",
                "SPED, XML e Domínio lado a lado",
                routes=("new-run", "run-detail"),
            )
        )
    if "closing" in codes:
        fiscal.append(
            link(
                "Fechamento por recibo",
                "closing:index",
                "Recibos e guias lidos, conferidos e baixados no checklist",
                routes=("document", "layouts", "layout"),
            )
        )
    if "delivery" in codes:
        fiscal.append(
            link(
                "Envio ao cliente",
                "delivery:index",
                "Guias e relatórios por e-mail, com histórico",
                routes=("compose", "detail", "account", "release-days"),
            )
        )
    if "folha" in codes:
        fiscal.append(
            link(
                "Folha",
                "folha:index",
                "Relatórios no Domínio, conferência e envio ao cliente",
                routes=("cycle", "send", "config"),
            )
        )
    if "admissions" in codes:
        fiscal.append(
            link(
                "Admissões",
                "admissions:index",
                "Ficha revisada e cadastro no Domínio",
                routes=("detail",),
            )
        )
    if "fap" in codes:
        fiscal.append(link("FAP", "fap:index", "Consulta anual e PDF oficial", routes=("batch",)))
    if "det" in codes:
        fiscal.append(link("DET", "det:index", "Mensagens não lidas, sem abrir", routes=("query",)))
    if "fgts" in codes:
        fiscal.append(link("FGTS Digital", "fgts:index", "Apuração, conferência no portal e guia"))
    group("fiscal", "Fiscal", fiscal)
    group(
        "accounting",
        "Contábil",
        [_reconciliation_link(context, link)] if "reconciliation" in codes else [],
    )
    group(
        "management",
        "Gestão",
        [
            link(
                "Lucrums",
                "profitability:overview",
                "Resultado e margem de cada cliente",
            ),
            link(
                "Colaboradores",
                "profitability:collaborators",
                "Horas da equipe e vínculos com o ERP",
                routes=("collaborator-detail",),
            ),
            link("Valor", "profitability:value", "Quanto cada pessoa gera"),
            link("Horas", "profitability:hours", "Conferir horas automáticas e F9"),
            link("Análises", "profitability:analyses", "A carteira por segmento e regime"),
        ]
        if "profitability" in codes
        else [],
    )
    group(
        "documents",
        "Documentos",
        [
            link(
                "Triagem de arquivos",
                "hub:triage",
                "Conferir e organizar anexos recebidos",
                routes=("triage-item",),
            ),
            link("Caixas de e-mail", "hub:triage-connections", "Origens dos arquivos da triagem"),
        ]
        if "triage" in codes
        else [],
    )
    settings = [
        link("Integrações", "hub:settings", "Conexões e configuração do escritório"),
    ]
    # D-319: só o escritório que vive de backup manual decide sozinho quem ainda atende.
    # Onde o Domínio sincroniza, a entrada não aparece, porque a origem é que manda.
    if backup_managed_source(context.get("office")) is not None:
        settings.append(
            link(
                "Empresas atendidas",
                "hub:backup-portfolio",
                "Ativar ou desativar as empresas da carteira",
            )
        )
    settings.append(
        link(
            "Consumo e contrato",
            "hub:settings",
            "Franquias, limites e contratação",
            fragment="#consumo",
        )
    )
    billing_roles = {"owner", "admin", "billing"}
    if _procuracao_mode(context) and membership and membership.role in billing_roles:
        settings.append(link("Assinatura", "hub:subscription", "Plano, limites e faturas"))
    if membership and membership.role in {"owner", "admin"}:
        settings.append(link("Equipe e acessos", "hub:team", "Pessoas e permissões"))
        if codes and not nfse_only:
            settings.append(
                link(
                    "Modelos de atividades",
                    "hub:activity-models",
                    "Regras, responsáveis e prazos da central operacional",
                )
            )
    if "profitability" in codes:
        settings.append(
            link(
                "Cálculo da rentabilidade",
                "profitability:settings",
                "Encargos, dias úteis e produtividade",
            )
        )
    settings.append(link("Primeiros passos", "hub:setup", "Preparar o escritório para operar"))
    group("settings", "Configurações", settings)
    return groups
