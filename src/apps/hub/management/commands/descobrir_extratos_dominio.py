"""D-453: uma passagem da descoberta de empresas com extrato importado no Domínio, fora da agenda.

Pede ao agente o extrato da competência das empresas candidatas (até `--limite`) e vincula as que já
chegaram com extrato. Nada é escrito no Domínio.

Exemplo:
    manage.py descobrir_extratos_dominio --escritorio <uuid> --competencia 2026-11 --limite 20
"""

from __future__ import annotations

import json
import re
from datetime import date
from typing import Any

from django.core.management.base import BaseCommand, CommandError, CommandParser

MONTH = re.compile(r"^([0-9]{4})-([0-9]{2})$")


class Command(BaseCommand):
    help = "Descobre empresas com extrato importado no Domínio e as vincula ao ciclo (D-453)."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument("--escritorio", required=True, help="UUID do escritório.")
        parser.add_argument("--competencia", required=True, help="Competência (AAAA-MM).")
        parser.add_argument("--limite", type=int, default=20, help="Máximo de pedidos novos.")

    def handle(self, *args: Any, **options: Any) -> None:
        from apps.hub.direct_use import direct_use_enabled
        from apps.hub.dominio_statement_discovery import office_actor, run_discovery
        from apps.organizations.models import Organization

        match = MONTH.match(options["competencia"].strip())
        if match is None or not 1 <= int(match[2]) <= 12:
            raise CommandError("Competência fora do formato AAAA-MM.")
        if options["limite"] < 0:
            raise CommandError("O limite não pode ser negativo.")
        office = Organization.objects.filter(pk=options["escritorio"]).first()
        if office is None or not direct_use_enabled(office):
            raise CommandError("Escritório não encontrado ou fora do uso direto (D-393).")
        actor = office_actor(office)
        if actor is None:
            raise CommandError("O escritório não tem vínculo de conta do ciclo revisado.")
        month = date(int(match[1]), int(match[2]), 1)
        report = run_discovery(office, month, actor=actor, limit=options["limite"])
        self.stdout.write(json.dumps({"competencia": month.isoformat(), **report}))
