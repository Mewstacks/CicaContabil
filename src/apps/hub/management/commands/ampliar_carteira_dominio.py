"""D-446: amplia a carteira só com o que está no Domínio (sem pedir nada à cliente).

Para cada conta com extrato importado no Domínio (inventário
`inspect-contad-statement-inventory.ps1`): vincula a conta bancária ao Razão pelo extrato
(`dominio_statement_link`), pede ao agente o extrato e as posições de títulos do mês (D-432) e o
Razão de cada conta vinculada. Nada é escrito no Domínio e nenhum lançamento é gerado.

Exemplo:
    manage.py ampliar_carteira_dominio --ator <uuid do usuário> --competencia 2026-10 \\
        --vinculo 281:3:2026-10 --vinculo 345:4:2026-10 --vinculo 345:5:2026-10
"""

from __future__ import annotations

import re
from collections import defaultdict
from datetime import date
from typing import Any
from uuid import uuid4

from django.core.management.base import BaseCommand, CommandError, CommandParser


def _retry(action: Any, attempts: int = 3) -> Any:
    """A fila do agente trava a linha do agente oficial a cada busca; um pedido simultâneo pode
    cair em deadlock (V-515). Tenta de novo, com pausa curta, antes de desistir."""
    import time

    from django.db import OperationalError

    for attempt in range(attempts):
        try:
            return action()
        except OperationalError:
            if attempt == attempts - 1:
                raise
            time.sleep(2 * (attempt + 1))
    return None


LINK = re.compile(r"^([0-9]{1,10}):([0-9]{1,7}):([0-9]{4}-[0-9]{2}(?:,[0-9]{4}-[0-9]{2})*)$")


class Command(BaseCommand):
    help = "Vincula contas pelo extrato do Domínio e pede fontes e Razão ao agente (D-446)."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("--ator", required=True, help="UUID do usuário que autoriza a ação.")
        parser.add_argument("--escritorio", help="UUID do escritório (padrão: o do usuário).")
        parser.add_argument(
            "--vinculo",
            action="append",
            default=[],
            help="EMPRESA:CONTA:AAAA-MM[,AAAA-MM] (códigos da empresa e da conta no Domínio).",
        )
        parser.add_argument("--competencia", help="Mês (AAAA-MM) das fontes e do Razão a pedir.")
        parser.add_argument(
            "--importar-extrato",
            action="store_true",
            help="Importa no uso direto o extrato do Domínio já recebido do mês (D-447) e roda "
            "conferência, regras e lançamento da conta.",
        )

    def handle(self, *args: Any, **options: Any) -> None:
        from django.db import OperationalError

        from apps.accounts.models import User
        from apps.hub.account_auto_link import AutoLinkError
        from apps.hub.dominio_source_requests import SourceRequestError, request_month_sources
        from apps.hub.dominio_statement_link import link_from_dominio_statement
        from apps.hub.ledger_requests import LedgerRequestError, _mapping, request_ledger
        from apps.hub.models import ClientCompany
        from apps.organizations.models import Membership

        actor = User.objects.filter(pk=options["ator"]).first()
        if actor is None:
            raise CommandError("Usuário não encontrado.")
        memberships = Membership.objects.filter(user=actor, is_active=True)
        if options["escritorio"]:
            memberships = memberships.filter(organization_id=options["escritorio"])
        if memberships.count() != 1:
            raise CommandError("Informe o escritório: o usuário tem mais de um, ou nenhum.")
        office = memberships.get().organization
        companies = ClientCompany.objects.filter(organization=office)
        links: dict[str, list[tuple[int, list[str]]]] = defaultdict(list)
        for raw in options["vinculo"]:
            match = LINK.match(raw.strip())
            if match is None:
                raise CommandError(f"Vínculo fora do formato EMPRESA:CONTA:AAAA-MM: {raw}")
            links[match[1]].append((int(match[2]), match[3].split(",")))
        month = None
        if options["competencia"]:
            year, number = (int(part) for part in options["competencia"].split("-"))
            month = date(year, number, 1)
        for code, accounts in sorted(links.items(), key=lambda item: int(item[0])):
            company = companies.filter(dominio_code=code).first()
            if company is None:
                self.stdout.write(f"EMPRESA {code}: sem cadastro no CICA")
                continue
            linked = []
            for account_code, months in accounts:
                try:
                    account, confirmed = _retry(
                        lambda account_code=account_code, months=months, company=company: (
                            link_from_dominio_statement(
                                office=office,
                                company=company,
                                account_code=account_code,
                                months=months,
                                actor=actor,
                                authorized_companies=companies,
                            )
                        )
                    )
                except (AutoLinkError, OperationalError) as exc:
                    self.stdout.write(f"EMPRESA {code} CONTA {account_code}: não vinculada ({exc})")
                    continue
                linked.append(account)
                self.stdout.write(
                    f"EMPRESA {code} CONTA {account_code}: vinculada"
                    + (f", meses confirmados {','.join(confirmed)}" if confirmed else "")
                )
            if month is None:
                continue
            if options["importar_extrato"]:
                self._import(code, company, linked, month, actor)
                continue
            try:
                jobs = _retry(
                    lambda company=company: request_month_sources(
                        company=company, actor=actor, month=month
                    )
                )
                waiting = sum(1 for job in jobs if job.state == "queued")
                self.stdout.write(f"EMPRESA {code}: fontes de {month:%m/%Y} — {waiting} na fila")
            except (SourceRequestError, OperationalError) as exc:
                self.stdout.write(f"EMPRESA {code}: fontes não pedidas ({exc})")
            for account in linked:
                try:
                    job, created = _retry(
                        lambda account=account: request_ledger(
                            account=account,
                            actor=actor,
                            month=month,
                            request_key=uuid4(),
                            expected_mapping_revision=_mapping(account)["revision"],
                        )
                    )
                    self.stdout.write(
                        f"EMPRESA {code} CONTA {account.ledger_code}: Razão de {month:%m/%Y} "
                        + ("pedido" if created else f"já pedido ({job.state})")
                    )
                except (LedgerRequestError, OperationalError) as exc:
                    self.stdout.write(
                        f"EMPRESA {code} CONTA {account.ledger_code}: Razão não pedido ({exc})"
                    )

    def _import(
        self, code: str, company: Any, accounts: list[Any], month: date, actor: Any
    ) -> None:
        from apps.hub.dominio_source_requests import month_sources
        from apps.hub.dominio_statement_import import import_dominio_statement
        from apps.hub.multisource.common import MultisourceError
        from apps.hub.reconciliation_service import ReconciliationError

        job = month_sources(company, month)["statement"]
        if job is None or job.state != "captured":
            self.stdout.write(f"EMPRESA {code}: extrato de {month:%m/%Y} ainda não recebido")
            return
        for account in accounts:
            try:
                result = _retry(
                    lambda account=account: import_dominio_statement(
                        job=job, account=account, actor=actor
                    )
                )
            except (MultisourceError, ReconciliationError) as exc:
                self.stdout.write(
                    f"EMPRESA {code} CONTA {account.ledger_code}: não importado ({exc})"
                )
                continue
            self.stdout.write(
                f"EMPRESA {code} CONTA {account.ledger_code}: extrato importado no uso direto; "
                + ", ".join(f"{key}={value}" for key, value in sorted(result.items()))
            )
