import re
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, cast
from uuid import UUID

from django import forms
from django.contrib.auth.forms import SetPasswordForm
from django.db.models import F, QuerySet
from django.forms import BaseFormSet, formset_factory

from apps.accounts.models import User
from apps.common.cnpj import normalize_cnpj
from apps.common.encryption import blind_index
from apps.fiscal_calendar.models import ReferenceStatus, TaxDeadlineRule
from apps.hub.controlplane import company_queryset_for_membership
from apps.hub.models import (
    AccountingPeriod,
    ActivityTemplate,
    ActivityTemplateAssignment,
    ClientCompany,
    CompanyAreaResponsible,
    CostCenter,
    DataSource,
    FinancialAccount,
    ImportBatch,
    LedgerAccount,
    OfficeProfile,
    PayrollPeriodSnapshot,
    ReconciliationRule,
    ReconciliationSourceFile,
)
from apps.hub.module_catalog import MODULES
from apps.organizations.models import Membership, Organization
from apps.platform.models import TenantUsagePolicy


class ReformAnalysisForm(forms.Form):
    company = forms.ModelChoiceField(
        queryset=ClientCompany.objects.none(),
        label="Empresa para análise",
        help_text="Escolha somente a empresa cujo possível impacto será conferido.",
        widget=forms.Select(attrs={"autocomplete": "off", "aria-describedby": "id_company_help"}),
    )
    reason = forms.CharField(
        label="O que precisa ser conferido para esta empresa?",
        help_text=(
            "Registre o indício e a verificação necessária; não conclua que a norma se aplica."
        ),
        max_length=500,
        widget=forms.Textarea(
            attrs={
                "rows": 4,
                "autocomplete": "off",
                "aria-describedby": "id_reason_help",
                "placeholder": (
                    "Ex.: confirmar se o serviço prestado entra na nova regra "
                    "antes de orientar o cliente…"
                ),
            }
        ),
    )


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    widget = MultipleFileInput

    def clean(self, data: Any, initial: Any = None) -> list[Any]:
        values = data if isinstance(data, (list, tuple)) else [data]
        return [super(MultipleFileField, self).clean(value, initial) for value in values]


class CompanyProfileForm(forms.ModelForm):  # type: ignore[type-arg]
    """The office's own profile of a client (D-277): regime, registrations, contact, owners."""

    class Meta:
        model = ClientCompany
        fields = (
            "tax_regime",
            "state_registration",
            "municipal_registration",
            "contact_name",
            "contact_email",
            "contact_phone",
        )
        widgets = {
            "state_registration": forms.TextInput(attrs={"autocomplete": "off"}),
            "municipal_registration": forms.TextInput(attrs={"autocomplete": "off"}),
            "contact_name": forms.TextInput(attrs={"autocomplete": "off"}),
            "contact_email": forms.EmailInput(attrs={"autocomplete": "off"}),
            "contact_phone": forms.TextInput(
                attrs={"autocomplete": "off", "inputmode": "tel", "placeholder": "(51) 99999-0000"}
            ),
        }
        labels = {
            "tax_regime": "Regime tributário",
            "state_registration": "Inscrição estadual",
            "municipal_registration": "Inscrição municipal",
            "contact_name": "Contato no cliente",
            "contact_email": "E-mail do contato",
            "contact_phone": "Telefone do contato",
        }

    def __init__(
        self,
        *args: Any,
        organization: Organization,
        candidates: list[tuple[str, str]],
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.organization = organization
        self.fields["tax_regime"].choices = [  # type: ignore[attr-defined]
            ("", "Não informado"),
            *ClientCompany.TaxRegime.choices,
        ]
        current = {
            row.area: str(row.user_id or "")
            for row in CompanyAreaResponsible.objects.filter(company=self.instance)
        }
        self.area_field_names: list[tuple[str, str]] = []
        for area, label in ActivityTemplate.Area.choices:
            name = f"responsible_{area}"
            self.fields[name] = forms.ChoiceField(
                label=f"Responsável {label.lower()}",
                required=False,
                choices=[("", "Sem responsável padrão"), *candidates],
                initial=current.get(area, ""),
            )
            self.area_field_names.append((area, name))

    def save_area_responsibles(self) -> list[str]:
        """Store the default owner per area; returns the areas that changed."""

        changed: list[str] = []
        for area, name in self.area_field_names:
            user_id = self.cleaned_data.get(name) or None
            row = CompanyAreaResponsible.objects.filter(company=self.instance, area=area).first()
            if (str(row.user_id) if row and row.user_id else None) == user_id:
                continue
            if user_id is None and row is not None:
                row.delete()
            elif row is None:
                CompanyAreaResponsible.objects.create(
                    organization=self.organization,
                    company=self.instance,
                    area=area,
                    user_id=user_id,
                )
            else:
                row.user_id = user_id
                row.save(update_fields=["user", "updated_at"])
            changed.append(area)
        return changed


class CompanyForm(forms.ModelForm):  # type: ignore[type-arg]
    class Meta:
        model = ClientCompany
        fields = ("name", "cnpj_masked", "dominio_code")
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "organization"}),
            "cnpj_masked": forms.TextInput(
                attrs={
                    "autocomplete": "off",
                    "inputmode": "text",
                    "placeholder": "00.000.000/0000-00…",
                }
            ),
            "dominio_code": forms.TextInput(
                attrs={"autocomplete": "off", "spellcheck": "false", "placeholder": "Ex.: 0101"}
            ),
        }
        labels = {
            "name": "Razão social ou nome fantasia",
            "cnpj_masked": "CNPJ",
            "dominio_code": "Código no Domínio",
        }

    def __init__(
        self,
        *args: Any,
        organization: Organization | None = None,
        require_dominio_code: bool = False,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.organization = organization
        if require_dominio_code:
            self.fields["dominio_code"].required = True
            self.fields["dominio_code"].error_messages["required"] = (
                "Este escritório exige o código do Domínio."
            )

    def clean_dominio_code(self) -> str:
        code = str(self.cleaned_data.get("dominio_code") or "").strip()
        if not code or self.organization is None:
            return code
        duplicate = ClientCompany.objects.filter(
            organization=self.organization, dominio_code=code
        ).exclude(pk=self.instance.pk)
        if duplicate.exists():
            raise forms.ValidationError("Outra empresa já usa este código.")
        return code

    def clean_cnpj_masked(self) -> str:
        value = str(self.cleaned_data.get("cnpj_masked") or "").strip()
        if not value:
            return ""
        cnpj = normalize_cnpj(value)
        return f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"


class OfficeIdentityForm(forms.ModelForm):  # type: ignore[type-arg]
    class Meta:
        model = OfficeProfile
        fields = ("legal_name", "cnpj")
        labels = {"legal_name": "Razão social", "cnpj": "CNPJ"}
        widgets = {
            "legal_name": forms.TextInput(
                attrs={"autocomplete": "organization", "placeholder": "Ex.: Escritório Contábil…"}
            ),
            "cnpj": forms.TextInput(
                attrs={
                    "autocomplete": "off",
                    "autocapitalize": "characters",
                    "spellcheck": "false",
                    "placeholder": "00.000.000/0000-00",
                }
            ),
        }

    def clean_cnpj(self) -> str:
        cnpj = normalize_cnpj(str(self.cleaned_data.get("cnpj") or ""))
        self.cnpj_hash = blind_index(cnpj, namespace="office-cnpj")
        if (
            OfficeProfile.objects.filter(cnpj_hash=self.cnpj_hash)
            .exclude(pk=self.instance.pk)
            .exists()
        ):
            raise forms.ValidationError("Este CNPJ já está vinculado a outro escritório.")
        return cnpj


class CollaboratorInvitationForm(forms.Form):
    """A workspace owner scopes a teammate before the invitation is sent."""

    full_name = forms.CharField(
        label="Nome",
        max_length=150,
        widget=forms.TextInput(attrs={"autocomplete": "name"}),
    )
    email = forms.EmailField(
        label="E-mail de trabalho",
        widget=forms.EmailInput(attrs={"autocomplete": "email", "spellcheck": "false"}),
    )
    role = forms.ChoiceField(
        label="Perfil",
        choices=(
            (Membership.Role.MANAGER, "Gestor"),
            (Membership.Role.OPERATOR, "Operador"),
            (Membership.Role.AUDITOR, "Auditor"),
            (Membership.Role.BILLING, "Financeiro"),
        ),
    )
    modules = forms.MultipleChoiceField(
        label="M\u00f3dulos permitidos",
        choices=(),
        widget=forms.CheckboxSelectMultiple,
        error_messages={"required": "Selecione ao menos um m\u00f3dulo."},
    )
    companies = forms.MultipleChoiceField(
        label="Empresas permitidas",
        choices=(),
        widget=forms.CheckboxSelectMultiple,
        error_messages={"required": "Selecione ao menos uma empresa."},
    )

    def __init__(
        self,
        *args: Any,
        companies: QuerySet[ClientCompany] | None = None,
        module_codes: set[str] | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        available = module_codes if module_codes is not None else set(MODULES)
        modules_field = cast(forms.MultipleChoiceField, self.fields["modules"])
        companies_field = cast(forms.MultipleChoiceField, self.fields["companies"])
        module_choices = [(code, MODULES[code].label) for code in MODULES if code in available]
        company_choices = [
            (str(company.id), company.name)
            for company in (companies or ClientCompany.objects.none())
        ]
        modules_field.choices = module_choices
        companies_field.choices = company_choices
        self._allowed_module_codes = {code for code, _label in module_choices}
        self._allowed_company_ids = {company_id for company_id, _label in company_choices}

    def clean_modules(self) -> list[str]:
        values = list(self.cleaned_data["modules"])
        if not set(values).issubset(self._allowed_module_codes):
            raise forms.ValidationError(
                "Selecione apenas m\u00f3dulos dispon\u00edveis neste escrit\u00f3rio."
            )
        return values

    def clean_companies(self) -> list[str]:
        values = list(self.cleaned_data["companies"])
        if not set(values).issubset(self._allowed_company_ids):
            raise forms.ValidationError("Selecione apenas empresas do seu escrit\u00f3rio.")
        return values


class CollaboratorAccessForm(CollaboratorInvitationForm):
    """The same explicit scope controls used after a teammate has joined."""

    can_acknowledge_dte = forms.BooleanField(
        required=False,
        label="Pode abrir mensagens DTE e registrar ciência",
    )

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.fields.pop("full_name")
        self.fields.pop("email")


class MultipleCertificateInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleCertificateField(forms.FileField):
    def clean(self, data: Any, initial: Any = None) -> list[Any]:
        clean_one = super().clean
        if isinstance(data, (list, tuple)):
            result = [clean_one(item, initial) for item in data]
        else:
            result = [clean_one(data, initial)]
        return result


class CertificateUploadForm(forms.Form):
    pfx_files = MultipleCertificateField(
        label="Certificados A1",
        widget=MultipleCertificateInput(
            attrs={
                "accept": ".pfx,.p12,application/x-pkcs12",
                "aria-describedby": "certificate-file-count",
                "data-certificate-files": "",
            }
        ),
    )
    common_password = forms.CharField(
        required=False,
        max_length=256,
        widget=forms.PasswordInput(
            render_value=False,
            attrs={
                "aria-describedby": "certificate-common-password-help",
                "autocomplete": "off",
                "spellcheck": "false",
            },
        ),
        label="Senha para abrir os certificados",
        help_text=(
            "Preencha se os arquivos selecionados usam a mesma senha. "
            "Deixe em branco somente para certificados sem senha ou com a senha no nome."
        ),
    )


class ActivationForm(forms.Form):
    password = forms.CharField(
        min_length=8,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password", "minlength": 8}),
        label="Criar senha",
        help_text="Use pelo menos 8 caracteres. Você pode colar uma senha do seu gerenciador.",
    )
    password_confirm = forms.CharField(
        min_length=8,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password", "minlength": 8}),
        label="Confirmar senha",
    )

    def clean(self) -> dict[str, Any]:
        cleaned = super().clean() or {}
        if cleaned.get("password") != cleaned.get("password_confirm"):
            self.add_error("password_confirm", "As senhas não conferem.")
        return cleaned


class OperationalEvidenceForm(forms.Form):
    reference = forms.CharField(
        required=False,
        max_length=180,
        label="Referência",
        help_text="Ex.: número do recibo ou nome do documento, sem dados pessoais desnecessários.",
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    summary = forms.CharField(
        max_length=500,
        label="O que foi confirmado",
        widget=forms.Textarea(attrs={"rows": 3, "autocomplete": "off"}),
    )


class OperationalBlockForm(forms.Form):
    reason = forms.CharField(
        max_length=500,
        label="Impedimento",
        widget=forms.Textarea(attrs={"rows": 3, "autocomplete": "off"}),
    )


class OperationalAssignmentForm(forms.Form):
    assignee = forms.ChoiceField(label="Responsável", required=False)
    expected_assignee = forms.CharField(required=False, widget=forms.HiddenInput)
    reason = forms.CharField(
        label="Motivo da atribuição ou redistribuição",
        max_length=500,
        widget=forms.Textarea(attrs={"rows": 3, "autocomplete": "off"}),
    )


DUE_MONTH_CHOICES = [
    (0, "Mesmo mês da competência"),
    (1, "Mês seguinte"),
    (2, "Dois meses depois"),
    (3, "Três meses depois"),
]


class ActivityTemplateForm(forms.ModelForm):  # type: ignore[type-arg]
    class Meta:
        model = ActivityTemplate
        fields = (
            "code",
            "title",
            "area",
            "description",
            "frequency",
            "due_month_offset",
            "legal_rule_code",
            "legal_due_day",
            "internal_due_day",
            "internal_lead_business_days",
            "evidence_requirement",
            "requires_processing_closed",
            "requires_accepted_obligation",
        )
        widgets = {
            "code": forms.TextInput(attrs={"autocomplete": "off", "spellcheck": "false"}),
            "title": forms.TextInput(attrs={"autocomplete": "off"}),
            "description": forms.Textarea(attrs={"rows": 3, "autocomplete": "off"}),
            "due_month_offset": forms.Select(
                choices=DUE_MONTH_CHOICES, attrs={"autocomplete": "off"}
            ),
            "legal_due_day": forms.NumberInput(attrs={"min": 1, "max": 31, "autocomplete": "off"}),
            "internal_due_day": forms.NumberInput(
                attrs={"min": 1, "max": 31, "autocomplete": "off"}
            ),
            "internal_lead_business_days": forms.NumberInput(
                attrs={"min": 0, "max": 30, "autocomplete": "off", "placeholder": "2"}
            ),
        }
        labels = {
            "code": "Código do modelo",
            "title": "Atividade esperada",
            "area": "Área",
            "description": "Orientação para a equipe",
            "frequency": "Periodicidade",
            "due_month_offset": "Mês do prazo",
            "legal_rule_code": "Prazo legal",
            "legal_due_day": "Dia do prazo legal informado",
            "internal_due_day": "Dia do prazo interno",
            "internal_lead_business_days": "Antecedência interna (dias úteis)",
            "evidence_requirement": "Comprovação necessária",
            "requires_processing_closed": "Exige processamento fechado para concluir",
            "requires_accepted_obligation": "Exige obrigação aceita para concluir",
        }

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        # D-277: the work of competência M is normally due in the following month.
        self.fields["due_month_offset"].required = False
        if not self.instance.pk and not self.is_bound:
            self.initial.setdefault("due_month_offset", 1)
        rules = (
            TaxDeadlineRule.objects.filter(status=ReferenceStatus.APPROVED)
            .order_by("code", "-version")
            .values_list("code", "title")
        )
        rule_choices: dict[str, str] = {}
        for code, title in rules:
            rule_choices.setdefault(code, title)
        self.fields["legal_rule_code"] = forms.ChoiceField(
            label="Prazo legal",
            required=False,
            choices=[("", "Sem regra da agenda tributária"), *rule_choices.items()],
            widget=forms.Select(attrs={"autocomplete": "off"}),
        )
        help_texts = {
            "code": (
                "Identificador estável, por exemplo fechamento-fiscal. "
                "Novas regras usam o mesmo código em uma nova versão."
            ),
            "title": "Comece com um verbo e descreva o resultado esperado pela equipe.",
            "description": "Inclua o critério de conferência e o que a pessoa precisa entregar.",
            "legal_due_day": "Somente sem regra da agenda tributária.",
            "internal_due_day": "Vazio: antecedência antes do prazo legal.",
        }
        for field_name, help_text in help_texts.items():
            self.fields[field_name].help_text = help_text

    def clean_due_month_offset(self) -> int:
        value = self.cleaned_data.get("due_month_offset")
        return 1 if value in (None, "") else int(value)

    def clean(self) -> dict[str, Any]:
        cleaned = super().clean() or {}
        if cleaned.get("legal_rule_code") and cleaned.get("legal_due_day"):
            self.add_error("legal_due_day", "Use a regra ou um dia informado, não os dois.")
        return cleaned

    def clean_code(self) -> str:
        code = str(self.cleaned_data["code"]).strip().lower()
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", code):
            raise forms.ValidationError("Use letras minúsculas, números e hífens, sem espaços.")
        return code


class ActivityTemplateAssignmentForm(forms.ModelForm):  # type: ignore[type-arg]
    class Meta:
        model = ActivityTemplateAssignment
        fields = ("template", "company", "assigned_to", "legal_due_day", "internal_due_day")
        widgets = {
            "template": forms.Select(attrs={"autocomplete": "off"}),
            "company": forms.Select(attrs={"autocomplete": "off"}),
            "assigned_to": forms.Select(attrs={"autocomplete": "off"}),
            "legal_due_day": forms.NumberInput(attrs={"min": 1, "max": 31, "autocomplete": "off"}),
            "internal_due_day": forms.NumberInput(
                attrs={"min": 1, "max": 31, "autocomplete": "off"}
            ),
        }
        labels = {
            "template": "Modelo",
            "company": "Empresa",
            "assigned_to": "Responsável padrão",
            "legal_due_day": "Sobrescrever prazo legal",
            "internal_due_day": "Sobrescrever prazo interno",
        }

    def __init__(
        self,
        *args: Any,
        organization: Organization | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        if organization is None:
            return
        self.instance.organization = organization
        template_field = cast("forms.ModelChoiceField[ActivityTemplate]", self.fields["template"])
        company_field = cast("forms.ModelChoiceField[ClientCompany]", self.fields["company"])
        assignee_field = cast("forms.ModelChoiceField[User]", self.fields["assigned_to"])
        template_field.queryset = ActivityTemplate.objects.filter(
            organization=organization, active=True
        )
        company_field.queryset = ClientCompany.objects.filter(
            organization=organization, active=True
        )
        assignee_field.queryset = User.objects.filter(
            organization_memberships__organization=organization,
            organization_memberships__is_active=True,
        ).distinct()
        self.fields[
            "assigned_to"
        ].help_text = "Somente pessoas com perfil operacional e acesso vigente à empresa."
        self.fields["legal_due_day"].help_text = "Deixe vazio para usar o prazo legal do modelo."
        self.fields[
            "internal_due_day"
        ].help_text = "Deixe vazio para usar o prazo interno do modelo."

    def clean(self) -> dict[str, Any]:
        cleaned = super().clean() or {}
        template = cleaned.get("template")
        company = cleaned.get("company")
        assignee = cleaned.get("assigned_to")
        if template is not None and company is not None:
            duplicate = ActivityTemplateAssignment.objects.filter(
                organization_id=self.instance.organization_id,
                template=template,
                company=company,
            )
            if self.instance.pk:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                self.add_error(
                    "company",
                    "Este modelo já está atribuído a esta empresa. "
                    "Revise a atribuição existente abaixo.",
                )
        if company is None or assignee is None:
            return cleaned
        membership = Membership.objects.filter(
            organization_id=self.instance.organization_id,
            user=assignee,
            is_active=True,
            user__is_active=True,
        ).first()
        if (
            membership is None
            or membership.role in {Membership.Role.AUDITOR, Membership.Role.BILLING}
            or not company_queryset_for_membership(membership).filter(pk=company.pk).exists()
        ):
            self.add_error(
                "assigned_to",
                "O responsavel precisa ter perfil operacional e carteira ativa para esta empresa.",
            )
        return cleaned


class EightCharacterSetPasswordForm(SetPasswordForm[User]):
    """Expose the server-side minimum to browsers in the reset flow."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        for field_name in ("new_password1", "new_password2"):
            self.fields[field_name].widget.attrs["minlength"] = 8


class ActivityGenerationForm(forms.Form):
    competence = forms.DateField(
        label="Competência",
        input_formats=("%Y-%m",),
        widget=forms.DateInput(attrs={"type": "month", "autocomplete": "off"}, format="%Y-%m"),
    )

    def clean_competence(self) -> Any:
        competence = self.cleaned_data["competence"]
        return competence.replace(day=1)


class DtePreparationForm(forms.Form):
    companies = forms.ModelMultipleChoiceField(
        queryset=ClientCompany.objects.none(),
        label="Empresas para consultar",
        widget=forms.CheckboxSelectMultiple,
        error_messages={
            "required": "Selecione ao menos uma empresa para preparar a consulta.",
            "invalid_choice": "A empresa selecionada n\u00e3o est\u00e1 no seu escopo.",
        },
    )

    def __init__(
        self,
        *args: Any,
        companies: QuerySet[ClientCompany] | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        company_field = cast(
            "forms.ModelMultipleChoiceField[ClientCompany]", self.fields["companies"]
        )
        candidates = list(companies) if companies is not None else []
        eligible_ids = []
        for company in candidates:
            try:
                normalize_cnpj(company.cnpj_masked)
            except forms.ValidationError:
                continue
            eligible_ids.append(company.id)
        self.scope_count = len(candidates)
        self.ineligible_count = self.scope_count - len(eligible_ids)
        company_field.queryset = (
            companies.filter(id__in=eligible_ids)
            if companies is not None
            else ClientCompany.objects.none()
        )

        def display_company(company: ClientCompany) -> str:
            return (
                company.name
                + (f" · Domínio {company.dominio_code}" if company.dominio_code else "")
                + (f" · {company.cnpj_masked}" if company.cnpj_masked else " · CNPJ ausente")
            )

        setattr(  # noqa: B010 - Django deliberately lets a choice field customize this method.
            company_field,
            "label_from_instance",
            display_company,
        )


class OfxImportForm(forms.Form):
    company = forms.ModelChoiceField(
        queryset=ClientCompany.objects.none(),
        label="Empresa",
        empty_label="Selecionar empresa",
    )
    ofx_file = forms.FileField(
        label="Arquivo OFX",
        widget=forms.ClearableFileInput(attrs={"accept": ".ofx,.qfx", "class": "sr-only"}),
    )

    def __init__(self, *args: Any, companies: QuerySet[ClientCompany], **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        company_field = cast("forms.ModelChoiceField[ClientCompany]", self.fields["company"])
        company_field.queryset = companies


class UsagePolicyForm(forms.Form):
    overage_mode = forms.ChoiceField(
        label="Quando a franquia acabar",
        choices=TenantUsagePolicy.OverageMode.choices,
    )
    warning_percent = forms.IntegerField(
        label="Avisar ao atingir (%)",
        min_value=1,
        max_value=100,
        widget=forms.NumberInput(attrs={"inputmode": "numeric"}),
    )
    monthly_overage_cap_brl = forms.DecimalField(
        label="Teto de excedente no mês (R$)",
        min_value=Decimal("0"),
        max_digits=10,
        decimal_places=2,
        required=False,
        help_text="Deixe em branco para usar apenas a regra do contrato.",
        widget=forms.NumberInput(attrs={"inputmode": "decimal", "step": "0.01"}),
    )

    def cap_cents(self) -> int:
        amount = self.cleaned_data["monthly_overage_cap_brl"]
        if amount is None:
            return 0
        return int((amount * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


class DataSourceForm(forms.Form):
    kind = forms.ChoiceField(
        label="Como seus dados chegam ao CICA?",
        choices=(
            (DataSource.Kind.DOMINIO_LOCAL_AGENT, "Domínio Local — sincronização automática"),
            (DataSource.Kind.DOMINIO_WEB_BACKUP, "Domínio Web — envio manual de backup"),
            (DataSource.Kind.OTHER_MANUAL, "Outro sistema — arquivos e cadastro manual"),
        ),
        widget=forms.Select(attrs={"autocomplete": "off"}),
    )


class UnifiedImportForm(forms.Form):
    kind = forms.ChoiceField(
        label="Tipo de informação",
        choices=ImportBatch.Kind.choices,
        widget=forms.Select(attrs={"autocomplete": "off"}),
    )
    upload = forms.FileField(
        label="Arquivo",
        widget=forms.ClearableFileInput(attrs={"accept": ".csv,.xlsx,.xml,.ofx,.qfx,.dom,.zip"}),
    )
    company = forms.ModelChoiceField(
        queryset=ClientCompany.objects.none(), required=False, label="Empresa do arquivo"
    )
    source_snapshot_at = forms.DateTimeField(
        required=False,
        label="Data e hora do backup",
        widget=forms.DateTimeInput(attrs={"type": "datetime-local", "autocomplete": "off"}),
    )
    backup_key = forms.CharField(
        required=False,
        max_length=255,
        label="Chave do arquivo do Onvio",
        help_text="Use a chave exibida ao lado do backup no Onvio.",
        widget=forms.PasswordInput(attrs={"autocomplete": "off"}),
    )

    def __init__(
        self,
        *args: Any,
        companies: QuerySet[ClientCompany],
        source_kind: str = "",
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        company_field = cast("forms.ModelChoiceField[ClientCompany]", self.fields["company"])
        company_field.queryset = companies
        if source_kind != DataSource.Kind.DOMINIO_WEB_BACKUP:
            kind_field = cast(forms.ChoiceField, self.fields["kind"])
            kind_field.choices = [
                choice
                for choice in ImportBatch.Kind.choices
                if choice[0] != ImportBatch.Kind.DOMINIO_BACKUP
            ]
        for name, field in self.fields.items():
            field.widget.attrs["aria-describedby"] = f"id_import-{name}-help"
            if self.is_bound and self.errors.get(name):
                field.widget.attrs["aria-invalid"] = "true"

    def clean(self) -> dict[str, Any]:
        cleaned = super().clean() or {}
        upload = cleaned.get("upload")
        kind = cleaned.get("kind")
        if upload is None or not kind:
            return cleaned
        suffix = str(upload.name).rsplit(".", 1)[-1].casefold() if "." in upload.name else ""
        allowed = {
            ImportBatch.Kind.COMPANIES: {"csv", "xlsx"},
            ImportBatch.Kind.OBLIGATIONS: {"csv", "xlsx"},
            ImportBatch.Kind.ACCOUNTING: {"csv", "xlsx"},
            ImportBatch.Kind.ACCOUNTING_BALANCES: {"csv", "xlsx"},
            ImportBatch.Kind.PAYROLL_TOTALS: {"csv", "xlsx"},
            ImportBatch.Kind.CASH_SCENARIO: {"csv", "xlsx"},
            ImportBatch.Kind.DRE_MAPPING: {"csv", "xlsx"},
            ImportBatch.Kind.FISCAL_XML: {"xml"},
            ImportBatch.Kind.BANK_OFX: {"ofx", "qfx"},
            ImportBatch.Kind.DOMINIO_BACKUP: {"dom", "zip"},
        }
        if suffix not in allowed.get(kind, set()):
            self.add_error("upload", "O formato do arquivo não corresponde ao tipo escolhido.")
        if kind in {ImportBatch.Kind.FISCAL_XML, ImportBatch.Kind.BANK_OFX} and not cleaned.get(
            "company"
        ):
            self.add_error("company", "Selecione a empresa deste arquivo.")
        if kind == ImportBatch.Kind.DOMINIO_BACKUP:
            if not cleaned.get("source_snapshot_at"):
                self.add_error("source_snapshot_at", "Informe a data e hora do backup.")
            if not cleaned.get("backup_key"):
                self.add_error("backup_key", "Informe a chave exibida no Onvio.")
        return cleaned


class FinancialAccountSelect(forms.Select):
    """Expose account ownership to the progressive client-side filter.

    The server remains the authorization boundary. The attribute only prevents an
    operator from selecting a visibly incompatible account after changing company.
    """

    def create_option(
        self,
        name: str,
        value: Any,
        label: int | str,
        selected: bool,
        index: int,
        subindex: int | None = None,
        attrs: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        instance = getattr(value, "instance", None)
        if isinstance(instance, FinancialAccount):
            option["attrs"]["data-company-id"] = str(instance.company_id)
        return option

    def optgroups(self, name: str, value: Any, attrs: dict[str, Any] | None = None) -> Any:
        groups = super().optgroups(name, value, attrs)
        current = {str(item) for item in value if item is not None}
        if getattr(self, "extra_selected", ""):  # D-473: keep the new-account choice on errors
            current.add(self.extra_selected)
        extra = getattr(self, "extra_options", [])
        for index, item in enumerate(extra, start=len(groups)):
            option = self.create_option(
                name, item["value"], item["label"], item["value"] in current, index
            )
            option["attrs"]["data-company-id"] = item["company_id"]
            if item.get("new_account"):  # D-473: the account form opens in step 2
                option["attrs"]["data-new-account"] = item["new_account"]
            if item.get("inflow_side"):
                option["attrs"]["data-inflow-side"] = item["inflow_side"]
            groups.append((None, [option], index))
        return groups


class ReconciliationUploadForm(forms.Form):
    purpose = forms.ChoiceField(
        label="O que você vai importar?",
        required=False,
        initial="general",
        choices=[
            ("general", "Arquivos gerais — não formam Razão independente"),
            ("independent_ledger", "Razão independente — CSV de partidas completas"),
        ],
    )
    company = forms.ModelChoiceField(
        queryset=ClientCompany.objects.none(),
        label="Empresa",
        empty_label="Selecione a empresa",
    )
    financial_account = forms.ModelChoiceField(
        queryset=FinancialAccount.objects.none(),
        required=False,
        label="Conta financeira",
        empty_label="Selecione a conta",
        widget=FinancialAccountSelect(attrs={"data-financial-account-select": ""}),
    )
    origin = forms.ChoiceField(label="Origem", choices=ReconciliationSourceFile.Origin.choices)
    physical_batch = forms.CharField(
        label="Lote físico",
        max_length=120,
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off", "placeholder": "Caixa 12, malote 3"}),
    )
    files = MultipleFileField(  # type: ignore[assignment]  # Django field name is intentional.
        label="Arquivos",
        widget=MultipleFileInput(attrs={"accept": ".ofx,.qfx,.csv,.xlsx,.pdf", "multiple": True}),
    )
    # D-473: account form inside step 2, used only when the account is not registered yet.
    new_bank_code = forms.CharField(
        label="Código do banco",
        max_length=20,
        required=False,
        widget=forms.TextInput(
            attrs={"inputmode": "numeric", "autocomplete": "off", "placeholder": "Ex.: 001"}
        ),
    )
    new_account_reference = forms.CharField(
        label="Agência e conta",
        max_length=160,
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off", "placeholder": "Ex.: 1234 56789-0"}),
    )
    new_inflow_side = forms.ChoiceField(
        label="Entrada no banco aparece no Razão como",
        required=False,
        choices=[("debit", "Débito"), ("credit", "Crédito")],
        initial="debit",
    )
    statement_month = forms.RegexField(
        r"\A[0-9]{4}-(?:0[1-9]|1[0-2])\Z",
        label="Mês do extrato",
        required=False,
        widget=forms.DateInput(attrs={"type": "month"}, format="%Y-%m"),
        error_messages={"invalid": "Informe o mês no formato AAAA-MM."},
    )

    def __init__(
        self,
        *args: Any,
        companies: QuerySet[ClientCompany],
        per_file_accounts: bool = False,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        # D-505: no uso direto a conta é escolhida por arquivo, na tabela do passo 3.
        self.per_file_accounts = per_file_accounts
        from apps.hub.account_auto_link import (
            AUTO_PREFIX,
            STATEMENT_PREFIX,
            bank_chart_options,
            statement_only_options,
        )

        if not self.is_bound:
            from django.utils import timezone

            previous = timezone.localdate().replace(day=1) - timedelta(days=1)
            self.fields["statement_month"].initial = previous.strftime("%Y-%m")
        self.independent_ledger_preview: list[dict[str, Any]] = []
        self.auto_chart_account_id = ""
        self.statement_only_company_id = ""
        raw_account = str(self.data.get("financial_account") or "") if self.is_bound else ""
        if raw_account.startswith(STATEMENT_PREFIX):
            try:
                self.statement_only_company_id = str(UUID(raw_account[len(STATEMENT_PREFIX) :]))
            except ValueError:
                self.statement_only_company_id = "invalid"
            data = self.data.copy()
            data["financial_account"] = ""
            self.data = data
        elif raw_account.startswith(AUTO_PREFIX):
            try:
                self.auto_chart_account_id = str(UUID(raw_account[len(AUTO_PREFIX) :]))
            except ValueError:
                self.auto_chart_account_id = "invalid"
            data = self.data.copy()
            data["financial_account"] = ""
            self.data = data
        company = cast("forms.ModelChoiceField[ClientCompany]", self.fields["company"])
        company.queryset = companies
        setattr(  # noqa: B010 - ModelChoiceField deliberately customizes visible labels.
            company,
            "label_from_instance",
            lambda item: (
                f"{item.name} · Domínio {item.dominio_code}" if item.dominio_code else item.name
            ),
        )
        company_id = self.data.get("company") if self.is_bound else None
        accounts = FinancialAccount.objects.filter(
            company__in=companies,
            organization_id=F("company__organization_id"),
            active=True,
        ).select_related("company")
        if company_id:
            try:
                accounts = accounts.filter(company_id=UUID(str(company_id)))
            except (ValueError, TypeError, AttributeError):
                accounts = accounts.none()
        financial_account_field = cast(
            "forms.ModelChoiceField[FinancialAccount]", self.fields["financial_account"]
        )
        financial_account_field.queryset = accounts.order_by("company__name", "name")

        def display_account(account: FinancialAccount) -> str:
            return f"{account.name} ({account.account_reference})"

        setattr(  # noqa: B010 - Django deliberately lets a choice field customize this method.
            financial_account_field,
            "label_from_instance",
            display_account,
        )
        widget = cast(FinancialAccountSelect, financial_account_field.widget)
        widget.extra_selected = (
            raw_account if raw_account.startswith((AUTO_PREFIX, STATEMENT_PREFIX)) else ""
        )
        chart_options = bank_chart_options(companies)
        widget.extra_options = [
            *chart_options,
            *statement_only_options(companies, chart_options),
        ]

    def clean(self) -> dict[str, Any]:
        cleaned = super().clean() or {}
        cleaned["purpose"] = cleaned.get("purpose") or "general"
        if hasattr(self.data, "getlist") and any(
            len(self.data.getlist(field)) > 1
            for field in (
                "purpose",
                "company",
                "financial_account",
                "origin",
                "physical_batch",
                "new_bank_code",
                "new_account_reference",
                "new_inflow_side",
                "statement_month",
            )
        ):
            self.add_error(None, "Informe cada campo do envio uma única vez.")
        for name in ("new_bank_code", "new_account_reference"):
            value = str(cleaned.get(name) or "")
            if any(ord(char) < 32 or ord(char) == 127 for char in value):
                self.add_error(name, "Use uma identificação sem quebras de linha ou controles.")
            cleaned[name] = " ".join(value.split())
        company = cleaned.get("company")
        financial_account = cleaned.get("financial_account")
        if self.auto_chart_account_id == "invalid" or self.statement_only_company_id == "invalid":
            self.add_error("financial_account", "Escolha uma conta da lista.")
        if (
            self.statement_only_company_id
            and isinstance(company, ClientCompany)
            and str(company.pk) != self.statement_only_company_id
        ):
            self.add_error(
                "financial_account", "Escolha uma conta financeira da empresa selecionada."
            )
        if (
            isinstance(company, ClientCompany)
            and isinstance(financial_account, FinancialAccount)
            and financial_account.company_id != company.id
        ):
            self.add_error(
                "financial_account", "Escolha uma conta financeira da empresa selecionada."
            )
        if (
            cleaned.get("origin") == ReconciliationSourceFile.Origin.BANK_STATEMENT
            and isinstance(company, ClientCompany)
            and FinancialAccount.objects.filter(company=company, active=True).exists()
            and financial_account is None
            and not self.auto_chart_account_id
            and not self.statement_only_company_id
            and not self.per_file_accounts
        ):
            self.add_error("financial_account", "Escolha a conta financeira do extrato.")
        if cleaned["purpose"] == "independent_ledger":
            if cleaned.get("origin") != ReconciliationSourceFile.Origin.ACCOUNTING:
                self.add_error("origin", "Para Razão independente, selecione Registros contábeis.")
            if not isinstance(financial_account, FinancialAccount):
                self.add_error("financial_account", "Escolha a conta financeira do Razão.")
            if not self.errors and isinstance(company, ClientCompany):
                from apps.hub.ledger_import import preview_ledger_uploads
                from apps.hub.reconciliation_service import ReconciliationError

                try:
                    self.independent_ledger_preview = preview_ledger_uploads(
                        organization=company.organization,
                        company=company,
                        financial_account=financial_account,
                        uploads=cleaned["files"],
                    )
                except ReconciliationError as exc:
                    self.add_error("files", str(exc))
        return cleaned


class ReconciliationMovementForm(forms.Form):
    occurred_on = forms.DateField(
        label="Data",
        required=False,
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date", "autocomplete": "off"}),
    )
    description = forms.CharField(
        label="Descrição",
        max_length=1000,
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    document_number = forms.CharField(
        label="Documento",
        max_length=160,
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    counterparty = forms.CharField(
        label="Contraparte",
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    debit_account_code = forms.CharField(
        label="Conta de débito",
        max_length=64,
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    credit_account_code = forms.CharField(
        label="Conta de crédito",
        max_length=64,
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    cost_center_code = forms.CharField(
        label="Centro de custo",
        max_length=64,
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    accounting_history = forms.CharField(
        label="Histórico contábil",
        max_length=500,
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    expected_revision = forms.IntegerField(widget=forms.HiddenInput)


class _ReconciliationCompanyScopedForm(forms.ModelForm):  # type: ignore[type-arg]
    """Keeps every accounting setup command inside the current office."""

    def __init__(self, *args: Any, companies: QuerySet[ClientCompany], **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        company = cast("forms.ModelChoiceField[ClientCompany]", self.fields["company"])
        company.queryset = companies
        # The configuration page owns one explicit company switcher. Keeping this
        # field in the submitted form, but not as a second visible selector, avoids
        # accidentally saving a setup record for a different company.
        company.widget = forms.HiddenInput()


class FinancialAccountForm(_ReconciliationCompanyScopedForm):
    class Meta:
        model = FinancialAccount
        fields = ("company", "name", "bank_code", "account_reference", "ledger_code", "active")
        labels = {
            "company": "Empresa",
            "name": "Nome da conta financeira",
            "bank_code": "Código do banco",
            "account_reference": "Agência e conta",
            "ledger_code": "Conta contábil vinculada",
            "active": "Conta ativa",
        }
        widgets = {
            "name": forms.TextInput(attrs={"autocomplete": "off"}),
            "bank_code": forms.TextInput(attrs={"autocomplete": "off", "inputmode": "numeric"}),
            "account_reference": forms.TextInput(attrs={"autocomplete": "off"}),
            "ledger_code": forms.TextInput(attrs={"autocomplete": "off"}),
        }

    def __init__(self, *args: Any, companies: QuerySet[ClientCompany], **kwargs: Any) -> None:
        super().__init__(*args, companies=companies, **kwargs)
        selected_company_id = (
            self.data.get("company") if self.is_bound else self.initial.get("company")
        )
        if isinstance(selected_company_id, ClientCompany):
            selected_company_id = selected_company_id.id
        accounts = (
            LedgerAccount.objects.filter(
                company_id=selected_company_id,
                company__in=companies,
                active=True,
                accepts_entries=True,
            ).order_by("code")
            if selected_company_id
            else LedgerAccount.objects.none()
        )
        self.fields["ledger_code"].widget = forms.Select(
            choices=[("", "Sem vínculo contábil por enquanto")]
            + [(account.code, f"{account.code} — {account.name}") for account in accounts]
        )
        self.fields[
            "ledger_code"
        ].help_text = "Escolha somente uma conta ativa que aceite lançamentos desta empresa."

    def clean(self) -> dict[str, Any]:
        cleaned = super().clean() or {}
        company = cleaned.get("company")
        ledger_code = str(cleaned.get("ledger_code") or "").strip()
        if (
            isinstance(company, ClientCompany)
            and ledger_code
            and not LedgerAccount.objects.filter(
                company=company,
                code=ledger_code,
                active=True,
                accepts_entries=True,
            ).exists()
        ):
            self.add_error(
                "ledger_code",
                "Cadastre uma conta contábil ativa que aceite lançamentos antes de vinculá-la.",
            )
        return cleaned


class LedgerAccountForm(_ReconciliationCompanyScopedForm):
    class Meta:
        model = LedgerAccount
        fields = ("company", "code", "name", "nature", "active", "accepts_entries")
        labels = {
            "company": "Empresa",
            "code": "Código",
            "name": "Nome da conta",
            "nature": "Natureza",
            "active": "Conta ativa",
            "accepts_entries": "Aceita lançamentos",
        }
        widgets = {
            "code": forms.TextInput(attrs={"autocomplete": "off", "spellcheck": "false"}),
            "name": forms.TextInput(attrs={"autocomplete": "off"}),
            "nature": forms.TextInput(
                attrs={"autocomplete": "off", "placeholder": "Ex.: ativo, despesa…"}
            ),
        }


class CostCenterForm(_ReconciliationCompanyScopedForm):
    class Meta:
        model = CostCenter
        fields = ("company", "code", "name", "active", "required")
        labels = {
            "company": "Empresa",
            "code": "Código",
            "name": "Nome do centro de custo",
            "active": "Centro ativo",
            "required": "Exigir em novos lançamentos",
        }
        widgets = {
            "code": forms.TextInput(attrs={"autocomplete": "off", "spellcheck": "false"}),
            "name": forms.TextInput(attrs={"autocomplete": "off"}),
        }


class AccountingPeriodForm(_ReconciliationCompanyScopedForm):
    class Meta:
        model = AccountingPeriod
        fields = ("company", "starts_on", "ends_on")
        labels = {"company": "Empresa", "starts_on": "Início", "ends_on": "Fim"}
        widgets = {
            "starts_on": forms.DateInput(attrs={"type": "date", "autocomplete": "off"}),
            "ends_on": forms.DateInput(attrs={"type": "date", "autocomplete": "off"}),
        }

    def clean(self) -> dict[str, Any]:
        cleaned = super().clean() or {}
        if (
            cleaned.get("starts_on")
            and cleaned.get("ends_on")
            and cleaned["ends_on"] < cleaned["starts_on"]
        ):
            self.add_error("ends_on", "O fim do período deve ser igual ou posterior ao início.")
        return cleaned


class AccountingPreviewForm(forms.Form):
    financial_account = forms.ModelChoiceField(
        queryset=FinancialAccount.objects.none(),
        label="Empresa e conta bancária",
        empty_label="Escolha a conta para conferir…",
        error_messages={"invalid_choice": "Escolha uma conta disponível na sua carteira."},
    )
    period_start = forms.DateField(
        label="Início do período",
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        input_formats=["%Y-%m-%d"],
    )
    period_end = forms.DateField(
        label="Fim do período",
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        input_formats=["%Y-%m-%d"],
    )

    def __init__(self, *args: Any, accounts: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.fields["financial_account"].queryset = accounts  # type: ignore[attr-defined]
        self.fields["financial_account"].label_from_instance = (  # type: ignore[attr-defined]
            lambda account: f"{account.company.name} · {account.name} · {account.account_reference}"
        )
        for field in self.fields.values():
            field.widget.attrs["autocomplete"] = "off"

    def clean(self) -> dict[str, Any]:
        cleaned = super().clean() or {}
        if (
            cleaned.get("period_start")
            and cleaned.get("period_end")
            and cleaned["period_start"] > cleaned["period_end"]
        ):
            self.add_error("period_end", "O fim deve ser igual ou posterior ao início.")
        return cleaned


class ReconciliationRuleForm(forms.Form):
    """A constrained, inspectable rule builder; it never accepts executable code."""

    CONDITION_FIELDS = (
        ("financial_account", "Conta financeira"),
        ("description", "Histórico"),
        ("counterparty", "Contraparte"),
        ("document", "Documento"),
        ("direction", "Natureza"),
        ("amount_cents", "Faixa de valor"),
    )
    OPERATORS = (
        ("equals", "É exatamente"),
        ("contains", "Contém"),
        ("regex", "Corresponde à expressão regular"),
        ("range", "Está na faixa de valor"),
    )
    CONDITION_GROUPS = (
        ("all", "Todas as condições devem coincidir"),
        ("any", "Basta uma das condições coincidir"),
    )

    company = forms.ModelChoiceField(queryset=ClientCompany.objects.none(), label="Empresa")
    name = forms.CharField(
        max_length=160,
        label="Nome da regra",
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    priority = forms.IntegerField(
        min_value=1,
        max_value=9999,
        initial=100,
        label="Prioridade",
        help_text="Menor número é avaliado primeiro. Regras conflitantes continuam em revisão.",
        widget=forms.NumberInput(attrs={"min": 1, "max": 9999, "inputmode": "numeric"}),
    )
    state = forms.ChoiceField(
        choices=ReconciliationRule.State.choices,
        initial=ReconciliationRule.State.DRAFT,
        label="Situação",
    )
    condition_field = forms.ChoiceField(choices=CONDITION_FIELDS, label="Quando o campo")
    condition_operator = forms.ChoiceField(choices=OPERATORS, label="Operador")
    condition_value = forms.CharField(
        max_length=160,
        required=False,
        label="Valor da condição",
        help_text=(
            "Para conta financeira, use a referência cadastrada. Para natureza, use entrada "
            "ou saída. Para faixa, informe os limites abaixo."
        ),
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    condition_group = forms.ChoiceField(
        choices=CONDITION_GROUPS,
        initial="all",
        required=False,
        label="Como combinar a condição adicional",
        help_text="A segunda condição é opcional. Use “todas” para tornar a regra mais específica.",
    )
    additional_condition_field = forms.ChoiceField(
        choices=(("", "Nenhuma condição adicional"), *CONDITION_FIELDS[:-1]),
        required=False,
        label="E também considerar",
    )
    additional_condition_operator = forms.ChoiceField(
        choices=(("", "Selecione o operador"), *OPERATORS[:-1]),
        required=False,
        label="Operador adicional",
    )
    additional_condition_value = forms.CharField(
        max_length=160,
        required=False,
        label="Valor adicional",
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    minimum_brl = forms.DecimalField(
        required=False,
        min_value=0,
        max_digits=14,
        decimal_places=2,
        label="Valor mínimo",
        widget=forms.NumberInput(attrs={"min": "0", "step": "0.01", "inputmode": "decimal"}),
    )
    maximum_brl = forms.DecimalField(
        required=False,
        min_value=0,
        max_digits=14,
        decimal_places=2,
        label="Valor máximo",
        widget=forms.NumberInput(attrs={"min": "0", "step": "0.01", "inputmode": "decimal"}),
    )
    debit_account_code = forms.CharField(
        max_length=64,
        required=False,
        label="Conta de débito",
        widget=forms.TextInput(attrs={"autocomplete": "off", "spellcheck": "false"}),
    )
    credit_account_code = forms.CharField(
        max_length=64,
        required=False,
        label="Conta de crédito",
        widget=forms.TextInput(attrs={"autocomplete": "off", "spellcheck": "false"}),
    )
    cost_center_code = forms.CharField(
        max_length=64,
        required=False,
        label="Centro de custo",
        widget=forms.TextInput(attrs={"autocomplete": "off", "spellcheck": "false"}),
    )
    accounting_history = forms.CharField(
        max_length=500,
        required=False,
        label="Histórico contábil",
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    require_review = forms.BooleanField(
        required=False,
        label="Enviar o resultado para revisão antes de lançar",
    )
    ignore = forms.BooleanField(
        required=False, label="Marcar os movimentos compatíveis como ignorados"
    )

    def __init__(self, *args: Any, companies: QuerySet[ClientCompany], **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        company = cast("forms.ModelChoiceField[ClientCompany]", self.fields["company"])
        company.queryset = companies
        company.widget = forms.HiddenInput()

    def clean(self) -> dict[str, Any]:
        cleaned = super().clean() or {}
        operator = cleaned.get("condition_operator")
        field = cleaned.get("condition_field")
        value = str(cleaned.get("condition_value") or "").strip()
        minimum = cleaned.get("minimum_brl")
        maximum = cleaned.get("maximum_brl")
        if operator == "range":
            if field != "amount_cents":
                self.add_error("condition_field", "A faixa de valor só pode usar o campo Valor.")
            if minimum is None or maximum is None:
                self.add_error("minimum_brl", "Informe os dois limites da faixa.")
            elif maximum < minimum:
                self.add_error(
                    "maximum_brl", "O valor máximo deve ser igual ou maior que o mínimo."
                )
        elif not value:
            self.add_error("condition_value", "Informe o valor que a regra deve reconhecer.")
        elif operator == "regex":
            if len(value) > 160:
                self.add_error("condition_value", "A expressão pode ter no máximo 160 caracteres.")
            else:
                try:
                    re.compile(value)
                except re.error:
                    self.add_error("condition_value", "A expressão regular não é válida.")
        additional_field = str(cleaned.get("additional_condition_field") or "")
        additional_operator = str(cleaned.get("additional_condition_operator") or "")
        additional_value = str(cleaned.get("additional_condition_value") or "").strip()
        if additional_field or additional_operator or additional_value:
            if not additional_field:
                self.add_error(
                    "additional_condition_field", "Escolha o campo da condição adicional."
                )
            if not additional_operator:
                self.add_error("additional_condition_operator", "Escolha o operador adicional.")
            if not additional_value:
                self.add_error("additional_condition_value", "Informe o valor adicional.")
            elif additional_operator == "regex":
                try:
                    re.compile(additional_value)
                except re.error:
                    self.add_error(
                        "additional_condition_value", "A expressão regular adicional não é válida."
                    )
        if not any(
            cleaned.get(key)
            for key in (
                "debit_account_code",
                "credit_account_code",
                "cost_center_code",
                "accounting_history",
                "require_review",
                "ignore",
            )
        ):
            self.add_error(None, "Defina ao menos uma ação para a regra.")
        company = cleaned.get("company")
        if isinstance(company, ClientCompany):
            from apps.hub.postable_accounts import account_accepts_entries

            for field_name in ("debit_account_code", "credit_account_code"):
                code = str(cleaned.get(field_name) or "")
                if code and not account_accepts_entries(company, code):
                    self.add_error(
                        field_name,
                        "Use o código reduzido de uma conta analítica e ativa do plano "
                        "desta empresa no Domínio.",
                    )
            cost_center = str(cleaned.get("cost_center_code") or "")
            if (
                cost_center
                and not CostCenter.objects.filter(
                    company=company, code=cost_center, active=True
                ).exists()
            ):
                self.add_error(
                    "cost_center_code", "Cadastre um centro de custo ativo antes de usá-lo."
                )
        return cleaned

    def condition_groups(self) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
        if self.cleaned_data["condition_operator"] == "range":
            value: object = {
                "min": int(self.cleaned_data["minimum_brl"] * 100),
                "max": int(self.cleaned_data["maximum_brl"] * 100),
            }
        else:
            value = self.cleaned_data["condition_value"]
        primary = {
            "field": self.cleaned_data["condition_field"],
            "operator": self.cleaned_data["condition_operator"],
            "value": value,
        }
        additional_field = str(self.cleaned_data.get("additional_condition_field") or "")
        if not additional_field:
            return [primary], []
        additional = {
            "field": additional_field,
            "operator": self.cleaned_data["additional_condition_operator"],
            "value": self.cleaned_data["additional_condition_value"],
        }
        if self.cleaned_data.get("condition_group") == "any":
            return [], [primary, additional]
        return [primary, additional], []

    def actions(self) -> dict[str, object]:
        actions = {
            key: self.cleaned_data[key]
            for key in (
                "debit_account_code",
                "credit_account_code",
                "cost_center_code",
                "accounting_history",
                "ignore",
            )
            if self.cleaned_data.get(key)
        }
        if self.cleaned_data.get("require_review"):
            actions["review"] = True
        return actions


class PayrollComparisonForm(forms.Form):
    left_snapshot = forms.ModelChoiceField(
        queryset=PayrollPeriodSnapshot.objects.none(),
        label="Fonte principal",
        help_text="Use como base o ERP ou a fonte que o escritório considera principal.",
        empty_label="Escolha a fonte principal",
        widget=forms.Select(attrs={"autocomplete": "off"}),
    )
    right_snapshot = forms.ModelChoiceField(
        queryset=PayrollPeriodSnapshot.objects.none(),
        label="Fonte para conferir",
        help_text="O CICA mostrará quanto esta fonte ficou acima ou abaixo da principal.",
        empty_label="Escolha a fonte para conferir",
        widget=forms.Select(attrs={"autocomplete": "off"}),
    )
    money_tolerance = forms.DecimalField(
        label="Tolerância monetária (R$)",
        help_text="Diferenças iguais ou menores a este valor ficam fora do resultado.",
        min_value=Decimal("0"),
        max_digits=14,
        decimal_places=2,
        required=False,
        initial=Decimal("0"),
        widget=forms.NumberInput(
            attrs={"autocomplete": "off", "inputmode": "decimal", "step": "0.01", "min": "0"}
        ),
    )

    def __init__(
        self, *args: Any, snapshots: QuerySet[PayrollPeriodSnapshot], **kwargs: Any
    ) -> None:
        super().__init__(*args, **kwargs)
        queryset = snapshots.order_by("-competence", "-observed_at")
        for field_name in ("left_snapshot", "right_snapshot"):
            field = cast("forms.ModelChoiceField[PayrollPeriodSnapshot]", self.fields[field_name])
            field.queryset = queryset
            cast(Any, field).label_from_instance = lambda snapshot: (
                f"{snapshot.competence:%m/%Y} | {snapshot.get_source_kind_display()} | "
                f"{snapshot.source_reference}"
            )

    def clean(self) -> dict[str, Any]:
        cleaned = super().clean() or {}
        left = cleaned.get("left_snapshot")
        right = cleaned.get("right_snapshot")
        if left is not None and right is not None:
            if left.pk == right.pk:
                self.add_error("right_snapshot", "Escolha uma segunda fonte para comparar.")
            elif left.company_id != right.company_id or left.competence != right.competence:
                self.add_error(
                    "right_snapshot",
                    "Escolha fontes da mesma empresa e competência.",
                )
        return cleaned

    def tolerance_cents(self) -> int:
        value = self.cleaned_data.get("money_tolerance") or Decimal("0")
        return int((value * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


class DreMappingRowForm(forms.Form):
    account_code = forms.CharField(
        label="Conta",
        max_length=80,
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    group = forms.CharField(
        label="Grupo DRE",
        max_length=160,
        required=False,
        widget=forms.TextInput(attrs={"autocomplete": "off"}),
    )
    sign = forms.TypedChoiceField(
        label="Sinal",
        choices=(("", "Escolha"), ("-1", "Inverter (-1)"), ("1", "Manter (1)")),
        coerce=int,
        required=False,
        empty_value=None,
        widget=forms.Select(attrs={"aria-label": "Sinal da conta"}),
    )

    def clean(self) -> dict[str, Any]:
        cleaned = super().clean() or {}
        account_code = str(cleaned.get("account_code") or "").strip()
        group = str(cleaned.get("group") or "").strip()
        sign = cleaned.get("sign")
        if not account_code and not group and sign is None:
            return cleaned
        if not account_code:
            self.add_error("account_code", "Informe a conta.")
        if not group:
            self.add_error("group", "Informe o grupo DRE.")
        if sign not in {-1, 1}:
            self.add_error("sign", "Escolha como o saldo entra no grupo.")
        cleaned["account_code"] = account_code
        cleaned["group"] = group
        return cleaned


class BaseDreMappingFormSet(BaseFormSet):  # type: ignore[type-arg]
    def clean(self) -> None:
        super().clean()
        seen: set[str] = set()
        mapped = 0
        for form in self.forms:
            if not hasattr(form, "cleaned_data"):
                continue
            account_code = str(form.cleaned_data.get("account_code") or "").strip()
            if not account_code:
                continue
            mapped += 1
            if account_code in seen:
                form.add_error("account_code", "Esta conta aparece mais de uma vez.")
            seen.add(account_code)
        if mapped == 0:
            raise forms.ValidationError("Inclua ao menos uma conta no mapa DRE.")


DreMappingFormSet = formset_factory(
    DreMappingRowForm, formset=BaseDreMappingFormSet, extra=5, max_num=250, validate_max=True
)
