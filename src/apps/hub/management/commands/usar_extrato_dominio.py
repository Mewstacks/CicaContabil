"""D-450: liga uma conta vinculada pelo OFX ao extrato importado no Domínio, desde uma competência.

Daí em diante, o ciclo da D-448 importa o extrato do Domínio nessa conta e o OFX do banco dessas
competências é recusado. A identificação da conta (a do OFX) não muda. Nada é escrito no Domínio.

Exemplo:
    manage.py usar_extrato_dominio --ator <uuid do usuário> --empresa 212 --conta 8 --desde 2026-10
"""

from __future__ import annotations

import re
from datetime import date
from typing import Any

from django.core.management.base import BaseCommand, CommandError, CommandParser

MONTH = re.compile(r"^([0-9]{4})-([0-9]{2})$")


class Command(BaseCommand):
    help = "Liga uma conta vinculada pelo OFX ao extrato do Domínio desde uma competência (D-450)."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("--ator", required=True, help="UUID do usuário que autoriza a ação.")
        parser.add_argument("--escritorio", help="UUID do escritório (padrão: o do usuário).")
        parser.add_argument("--empresa", required=True, help="Código da empresa no Domínio.")
        parser.add_argument("--conta", required=True, help="Conta contábil do banco no Domínio.")
        parser.add_argument("--desde", required=True, help="Competência inicial (AAAA-MM).")

    def handle(self, *args: Any, **options: Any) -> None:
        from apps.accounts.models import User
        from apps.hub.dominio_statement_import import use_dominio_statement
        from apps.hub.models import FinancialAccount
        from apps.hub.multisource.common import MultisourceError
        from apps.organizations.models import Membership

        match = MONTH.match(options["desde"].strip())
        if match is None or not 1 <= int(match[2]) <= 12:
            raise CommandError("Competência fora do formato AAAA-MM.")
        start = date(int(match[1]), int(match[2]), 1)
        actor = User.objects.filter(pk=options["ator"]).first()
        if actor is None:
            raise CommandError("Usuário não encontrado.")
        memberships = Membership.objects.filter(user=actor, is_active=True)
        if options["escritorio"]:
            memberships = memberships.filter(organization_id=options["escritorio"])
        if memberships.count() != 1:
            raise CommandError("Informe o escritório: o usuário tem mais de um, ou nenhum.")
        office = memberships.get().organization
        accounts = list(
            FinancialAccount.objects.filter(
                organization=office,
                company__dominio_code=str(options["empresa"]).strip(),
                ledger_code=str(options["conta"]).strip(),
                active=True,
            ).exclude(account_reference__startswith="dominio-extrato:")
        )
        if len(accounts) != 1:
            raise CommandError(
                f"Esperava uma conta ativa por OFX da empresa {options['empresa']} com a conta "
                f"contábil {options['conta']}; achei {len(accounts)}."
            )
        try:
            changed = use_dominio_statement(account=accounts[0], start=start, actor=actor)
        except MultisourceError as exc:
            raise CommandError(str(exc)) from exc
        state = "ligada" if changed else "já estava ligada"
        self.stdout.write(
            f"EMPRESA {options['empresa']} CONTA {options['conta']}: {state} ao extrato do "
            f"Domínio desde {start:%Y-%m}."
        )
