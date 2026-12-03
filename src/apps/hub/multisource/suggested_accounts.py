"""Contas sugeridas para cada parte da simulação — D-420, PC-33 (padrão provisório, a confirmar).

A sugestão repete a prática observada no Razão de setembro/2026 da SURIA (V-477): cada tipo de
parte recebe a conta que a contadora usou para o mesmo tipo de movimento, procurada **pelo nome** no
plano de contas da empresa (descoberta D-373). A conta analítica do cliente ou fornecedor da baixa
é procurada pelo nome da parte. Nada vira lançamento: é evidência para a contadora confirmar (Q-50
e seguintes).

D-438 (V-505): os 13 meses de lançamentos da SURIA no Domínio (10/2025 a 10/2026) confirmaram as
contas de setembro e acrescentaram a outra ponta do lote onde o banco passa por uma conta de
passagem: folha, pró-labore e fatura do cartão, além da guia da folha e da conta de passivo do
ICMS diferencial.

D-442 (V-506, outubro com o plano completo): com mais de uma conta de mesmo nome valem as que
tiveram movimento nos 13 meses (`padroes.json`); nome abreviado no caixa/extrato; saque em dinheiro
contra CAIXA; guia federal da folha pelo nome "Receita Federal"/DARF; recebimento sem cliente no
plano como adiantamento de clientes.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from apps.hub.multisource.common import (
    MultisourceError,
    abbreviation_match,
    names_match,
    normalize_name,
)
from apps.hub.multisource.matching import LineResult, Part, SimulationResult

# Nomes de conta da prática de setembro/2026 (Razão da conta Sicredi da SURIA).
RECEIPT_BANK = "COBRANCA"
PAYMENT_BANK = "PAGAMENTO DE FORNECEDORES"
INTEREST = "JUROS ATIVOS"
INVESTMENT = "APLICACAO SICREDINVEST AUTOMATICO"
INVESTMENT_INCOME = "RECEITA DE APLICACOES FINANCEIRAS"
INVESTMENT_TAX = "IRRF S APLICACAO FINANCEIRA"
LOAN_INTEREST = "JUROS PASSIVOS"
CASH = "CAIXA"
WITHHOLDING_PAYABLE = "CONTRIBUICOES FEDERAIS A RECOLHER"
CUSTOMER_ADVANCE = "ADIANTAMENTO DE CLIENTES"
ADVANCE_NOTE = (
    "pagador sem conta de cliente no plano: pagamento antes da nota ou por terceiro; a contadora "
    "compensa com o cliente depois (prática de 13 meses, D-442)"
)
CASH_WITHDRAWAL_NOTE = (
    "saque em dinheiro vai para o caixa (prática de 13 meses); a natureza do caixa vale para a "
    "saída do caixa (D-442)"
)
TAB_ACCOUNTS = {"CEF": "CAIXA ECONOMICA FEDERAL", "SICREDI": "BANCO SICREDI"}
CARD_PAYABLE = "CARTAO DE CREDITO*@2"
# Natureza informada pelo caixa do cliente -> contas (nome ou início do nome; `@2` = só do passivo)
# da ponta do banco e, quando o lote passa por conta de passagem, da outra ponta (baixa).
NATURE_RULES: tuple[tuple[str, tuple[str, ...], tuple[str, ...], str], ...] = (
    (r"TARIFA|CESTA|CUSTAS|PROTESTO", ("DESPESAS BANCARIAS",), (), ""),
    (r"FGTS", ("FGTS A RECOLHER",), (), ""),
    (r"SIMPLES", ("SIMPLES A RECOLHER",), (), ""),
    (
        r"ICMS|DIFAL|DIFERENCIAL",
        ("ICMS DIFERENCIAL S COMPRAS@2",),
        (),
        "conta do passivo; a de mesmo nome no resultado é a da apropriação",
    ),
    (r"CONSIGNADO", ("EMPRESTIMOS CONSIGNADOS",), (), ""),
    (
        r"INSS|DCTF|PREVIDENCI|\bGPS\b|RECEITA FED|\bDARF\b",
        ("INSS A RECOLHER", "CONTRIBUICOES FEDERAIS A RECOLHER", "IRF A RECOLHER"),
        (),
        "guia da folha desdobrada nessas contas todo mês; a divisão vem da guia",
    ),
    (
        r"DISTRIBUI\w* LUCRO|LUCROS",
        ("EMPRESTIMO AO SOCIO*", "EMPRESTIMO A SOCIA*"),
        (),
        "PIX aos sócios lançado como empréstimo aos sócios, meio a meio, e reclassificado para "
        "lucros distribuídos no fim do mês",
    ),
    (r"PRO ?LABORE", (PAYMENT_BANK,), ("PRO-LABORE A PAGAR",), "prática de 13 meses"),
    (
        r"SALARIO|FOLHA|ESTAGIAR",
        (PAYMENT_BANK,),
        ("SALARIOS E ORDENADOS A PAGAR",),
        "prática de 13 meses",
    ),
    (r"FATURA|CARTAO", (PAYMENT_BANK,), (CARD_PAYABLE,), "fatura do cartão desde 12/2025"),
)


@dataclass(frozen=True)
class ChartAccount:
    code: int
    classification: str
    name: str

    def __str__(self) -> str:
        return f"{self.code} {self.name}"


@dataclass(frozen=True)
class Suggestion:
    role: str  # "banco" (contrapartida do banco) ou "baixa" (lançamento da baixa do título)
    accounts: tuple[ChartAccount, ...]
    note: str = ""

    def __str__(self) -> str:
        names = " + ".join(str(a) for a in self.accounts) or "sem conta no plano"
        return f"{self.role}: {names}" + (f" ({self.note})" if self.note else "")


def _plain(value: str) -> str:
    # O Domínio acrescenta " - código" ao nome do cliente/fornecedor no plano e nos relatórios.
    return normalize_name(re.sub(r"\s*-\s*\d+\s*$", "", value or ""))


class Chart:
    """Contas analíticas ativas de um plano, para procurar por nome."""

    def __init__(self, rows: Iterable[dict[str, object]]):
        self.accounts: list[ChartAccount] = []
        groups: dict[str, str] = {}
        for row in rows:
            name = str(row.get("account_name_raw") or "").strip()
            classification = str(row.get("classification_raw") or "").strip()
            kind = str(row.get("account_type_raw") or "").strip()
            if kind == "S":
                groups[_plain(name)] = classification
                continue
            if str(row.get("account_status_raw") or "").strip() == "I":
                continue
            self.accounts.append(ChartAccount(int(str(row["account_code"])), classification, name))
        self.by_name: dict[str, list[ChartAccount]] = {}
        for account in self.accounts:
            self.by_name.setdefault(_plain(account.name), []).append(account)
        self.by_code = {str(a.code): a for a in self.accounts}
        self.customers = groups.get("CLIENTES", "")
        self.suppliers = groups.get("FORNECEDORES", "")
        self.used: frozenset[str] = frozenset()  # D-442: contas com movimento nos 13 meses

    def with_usage(self, codes: Iterable[str]) -> Chart:
        self.used = frozenset(str(c) for c in codes)
        return self

    def _used_only(self, found: tuple[ChartAccount, ...]) -> tuple[ChartAccount, ...]:
        """D-442 item 1: com mais de uma conta, só as que tiveram movimento na janela, se houver."""
        if len(found) > 1 and self.used:
            used = tuple(a for a in found if str(a.code) in self.used)
            if used:
                return used
        return found

    def _exact(self, kind: str, name: str) -> tuple[ChartAccount, ...]:
        prefix = self.customers if kind == "receivable" else self.suppliers
        wanted = _plain(name)
        if not prefix or not wanted:
            return ()
        found = tuple(
            a for a in self.by_name.get(wanted, ()) if a.classification.startswith(prefix)
        )
        return self._used_only(found)

    def __len__(self) -> int:
        return len(self.accounts)

    def named(self, pattern: str) -> tuple[ChartAccount, ...]:
        """Conta de nome igual; `*` no fim aceita qualquer complemento (ex.: um por sócio) e
        `@N` só aceita classificação que começa por N (o plano repete nomes entre grupos)."""
        pattern, _, group = pattern.partition("@")
        wanted = _plain(pattern.rstrip("*"))
        if pattern.endswith("*"):
            found = tuple(
                a for key, items in self.by_name.items() if key.startswith(wanted) for a in items
            )
        else:
            found = tuple(self.by_name.get(wanted, ()))
        return tuple(a for a in found if a.classification.startswith(group))

    def party(self, kind: str, name: str, code: str = "") -> tuple[ChartAccount, ...]:
        prefix = self.customers if kind == "receivable" else self.suppliers
        if not prefix or not _plain(name):
            return ()
        # V-477: o código do cliente/fornecedor na posição do Domínio é o código da conta analítica.
        exact = self.by_code.get(code.strip()) if code.strip().isdigit() else None
        if exact is not None and exact.classification.startswith(prefix):
            return (exact,)
        # D-442 item 1: sem código nem nome igual, o título da posição procura como o do mês.
        return self._exact(kind, name) or self.party_by_name(kind, name)

    def party_by_name(self, kind: str, name: str) -> tuple[ChartAccount, ...]:
        """Conta do cliente/fornecedor só pelo nome (D-439): igual, ou a única cujo nome contém o
        nome truncado do extrato/caixa ("PULZE INDUSTRIA E C")."""
        passage = {_plain(RECEIPT_BANK), _plain(PAYMENT_BANK)}  # contas de passagem no mesmo grupo
        exact = tuple(a for a in self._exact(kind, name) if _plain(a.name) not in passage)
        if exact:
            return exact
        prefix = self.customers if kind == "receivable" else self.suppliers
        if not prefix or not _plain(name):
            return ()
        pool = [
            a
            for a in self.accounts
            if a.classification.startswith(prefix) and _plain(a.name) not in passage
        ]
        # D-439: nome truncado; D-442 item 2: nome abreviado, só se o truncado não achar nada.
        for matches in (
            lambda a: names_match(name, _plain(a.name)),
            lambda a: abbreviation_match(name, a.name),
        ):
            found = self._used_only(tuple(a for a in pool if matches(a)))
            if len(found) == 1:
                return found
            if found:
                # Várias: só servem (para escolher) se todas tiveram movimento nos 13 meses.
                return found if all(str(a.code) in self.used for a in found) else ()
        return ()

    def containing_digits(self, digits: str) -> tuple[ChartAccount, ...]:
        return tuple(
            a
            for a in self.accounts
            if digits and digits in re.sub(r"\D", "", a.name) and not a.name.startswith("(-)")
        )


def read_chart_jsonl(content: bytes, chart_company_code: int) -> Chart:
    """Plano no contrato da descoberta D-373 (`chart-accounts.jsonl`), filtrado pela empresa."""
    rows = []
    for number, line in enumerate(content.decode("utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise MultisourceError(f"Plano de contas: linha {number} inválida.") from exc
        if row.get("chart_company_code") == chart_company_code:
            rows.append(row)
    if not rows:
        raise MultisourceError(f"Plano de contas: empresa do plano {chart_company_code} ausente.")
    return Chart(rows)


def read_usage_json(content: bytes, chart_company_code: int) -> frozenset[str]:
    """Contas com movimento no relatório de padrões de 13 meses (D-438), para a D-442 item 1."""
    try:
        data = json.loads(content.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise MultisourceError("Padrões: arquivo JSON inválido.") from exc
    if not isinstance(data, dict) or data.get("completed") is not True:
        raise MultisourceError("Padrões: relatório incompleto.")
    accounts = data.get("accounts")
    codes = frozenset(
        str(code)
        for code, info in (accounts.items() if isinstance(accounts, dict) else ())
        if isinstance(info, dict) and info.get("chart_company") == chart_company_code
    )
    if not codes:
        raise MultisourceError(f"Padrões: plano da empresa {chart_company_code} ausente.")
    return codes


def _bank_side(line: LineResult) -> str:
    return RECEIPT_BANK if line.bank.amount_cents > 0 else PAYMENT_BANK


def _nature(line: LineResult, part: Part, chart: Chart) -> list[Suggestion]:
    if (
        line.bank.amount_cents < 0
        and line.bank.account != CASH
        and re.search(r"\bSAQUE\b", line.bank.description.upper())
    ):
        return [Suggestion("banco", chart.named(CASH), CASH_WITHDRAWAL_NOTE)]  # D-442 item 3
    text = _plain(part.label)
    for pattern, names, settlement, note in NATURE_RULES:
        if re.search(pattern, text):
            found = tuple(a for name in names for a in chart.named(name))
            suggestions = [Suggestion("banco", found, note)]
            if settlement:
                other = tuple(a for name in settlement for a in chart.named(name))
                suggestions.append(Suggestion("baixa", other))
            return suggestions
    if line.bank.tax_id or line.bank.counterparty:
        # Em setembro, todo PIX/boleto pago foi contra PAGAMENTO DE FORNECEDORES e todo recebido
        # contra COBRANÇA.
        return [Suggestion("banco", chart.named(_bank_side(line)))]
    return []


def suggest_part(
    line: LineResult, part: Part, chart: Chart, result: SimulationResult
) -> list[Suggestion]:
    """Sugestões para uma parte; lista vazia quando a prática de setembro não cobre o caso."""
    if part.kind in ("receivable", "payable"):
        item = result.installments.get(part.installment_key) if part.installment_key else None
        bank = RECEIPT_BANK if part.kind == "receivable" else PAYMENT_BANK
        if item is not None:
            party = chart.party(part.kind, item.party_name, item.party_code)
        else:
            party = chart.party_by_name(part.kind, part.party)  # D-439: título emitido no mês
            if not party and part.kind == "receivable":
                advance = chart.named(CUSTOMER_ADVANCE)  # D-442 item 5
                if advance:
                    return [
                        Suggestion("banco", chart.named(bank)),
                        Suggestion("baixa", advance, ADVANCE_NOTE),
                    ]
        found = [
            Suggestion("banco", chart.named(bank)),
            Suggestion("baixa", party, "" if party else "conta do cliente/fornecedor não achada"),
        ]
        if part.kind == "payable":
            # D-445 item 5: PIS/COFINS/CSLL retidos vão na baixa; o IRRF já entrou com a nota.
            found.append(Suggestion("retencao", chart.named(WITHHOLDING_PAYABLE)))
        return found
    if part.kind == "interest":
        return [
            Suggestion("banco", chart.named(RECEIPT_BANK)),
            Suggestion("baixa", chart.named(INTEREST), "Q-53"),
        ]
    if part.kind == "document":
        return [Suggestion("banco", chart.named(_bank_side(line)), "título fora da posição")]
    if part.kind == "investment":
        return [Suggestion("banco", chart.named(INVESTMENT))]
    if part.kind == "transfer":
        other = part.source.upper()
        return [Suggestion("banco", chart.named(TAB_ACCOUNTS.get(other, other)), "Q-57")]
    if part.kind == "loan":
        contract = re.search(r"Empréstimo (\S+)", part.label)
        digits = re.sub(r"\D", "", contract[1]) if contract else ""
        principal = chart.containing_digits(digits)
        # D-445 item 6 (Q-55 pelo histórico): a parcela vai inteira para a conta do contrato no
        # passivo circulante, a de menor classificação; a contadora não separa os juros.
        current = sorted(principal, key=lambda a: a.classification)[:1]
        return [
            Suggestion(
                "banco",
                tuple(current),
                "parcela inteira na conta do contrato (prática de 13 meses, D-445)",
            )
        ]
    if part.kind == "card":
        return [
            Suggestion("banco", chart.named(PAYMENT_BANK), "prática de 13 meses (Q-56)"),
            Suggestion("baixa", chart.named(CARD_PAYABLE)),
        ]
    if part.kind == "nature":
        return _nature(line, part, chart)
    return []


@dataclass
class AccountSuggestions:
    by_part: dict[int, list[Suggestion]]
    parts: int
    covered: int
    missing_party: int
    roles: Counter[str]

    def for_part(self, part: Part) -> list[Suggestion]:
        return self.by_part.get(id(part), [])

    def text(self, part: Part) -> str:
        return "; ".join(str(s) for s in self.for_part(part))


def suggest_accounts(result: SimulationResult, chart: Chart) -> AccountSuggestions:
    by_part: dict[int, list[Suggestion]] = {}
    parts = covered = missing_party = 0
    roles: Counter[str] = Counter()
    for line in result.lines:
        for part in line.parts:
            parts += 1
            found = suggest_part(line, part, chart, result)
            by_part[id(part)] = found
            if found and all(s.accounts for s in found):
                covered += 1
            missing_party += part.kind in ("receivable", "payable") and any(
                s.role == "baixa" and not s.accounts for s in found
            )
            for suggestion in found:
                for account in suggestion.accounts:
                    roles[f"{suggestion.role}: {account}"] += 1
    return AccountSuggestions(by_part, parts, covered, missing_party, roles)


def summary_lines(suggestions: AccountSuggestions, *, chart_size: int, used: int = 0) -> list[str]:
    lines = [
        "",
        "## Contas sugeridas — a confirmar com a contadora (D-420)",
        "",
        f"- Plano de contas lido: {chart_size} contas analíticas ativas.",
        *(
            [f"- Contas com movimento nos 13 meses, para desempatar nomes iguais (D-442): {used}."]
            if used
            else []
        ),
        f"- Partes com conta sugerida: {suggestions.covered} de {suggestions.parts}.",
        "- Baixas sem conta do cliente/fornecedor com o mesmo nome no plano: "
        f"{suggestions.missing_party}.",
        "- Prática observada no Razão de setembro; nenhuma sugestão vira lançamento.",
        "",
        "| Uso | Partes |",
        "|---|---:|",
    ]
    banco = [(k, n) for k, n in suggestions.roles.most_common() if k.startswith("banco:")]
    for key, count in banco[:15]:
        lines.append(f"| {key} | {count} |")
    baixa = sum(n for k, n in suggestions.roles.items() if k.startswith("baixa:"))
    lines.append(f"| baixa: contas de clientes, fornecedores e juros | {baixa} |")
    return lines


def chart_for_company(company: object) -> Chart | None:
    """Plano da empresa pela descoberta D-373 mais recente e consistente; None sem plano único."""
    from apps.hub.account_auto_link import _owners
    from apps.hub.account_discovery import latest_consistent_discovery
    from apps.hub.models import (
        ReconciliationCompanyDiscovery,
        ReconciliationDiscoveredChartAccount,
    )

    office = getattr(company, "organization", None)
    discovery = latest_consistent_discovery(office) if office is not None else None
    if discovery is None:
        return None
    record = ReconciliationCompanyDiscovery.objects.filter(
        discovery=discovery, organization=office, company=company
    ).first()
    plans: Sequence[int] = sorted(set(_owners(record))) if record else ()
    if len(plans) != 1:
        return None
    rows = ReconciliationDiscoveredChartAccount.objects.filter(
        discovery=discovery, organization=office, chart_company_code=plans[0]
    ).values_list("row", flat=True)
    chart = Chart(rows)
    return chart if len(chart) else None
