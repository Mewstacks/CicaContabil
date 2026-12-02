"""Fora do expediente o Neon do CICA só acorda se uma pessoa usar o sistema.

O agente Windows chama a API a cada ciclo (autenticação e leituras no banco) e as tarefas de
recuperação do beat rodam a cada 15 minutos: os dois mantinham o compute do Neon ligado 24 h.
O portão responde 503 às rotas do agente antes de qualquer consulta; o agente trata 503 como erro
temporário (HttpRequestException, espera de 1 a 5 min) e retoma sozinho quando a janela abre.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

import pytest
from django.core.cache import cache
from django.urls import reverse

from apps.common import offhours

BRT = ZoneInfo("America/Sao_Paulo")
MON_10H = datetime(2026, 11, 30, 10, 0, tzinfo=BRT)
MON_06H59 = datetime(2026, 11, 30, 6, 59, tzinfo=BRT)
MON_22H = datetime(2026, 11, 30, 22, 0, tzinfo=BRT)
SAT_19H59 = datetime(2026, 12, 5, 19, 59, tzinfo=BRT)
SAT_20H = datetime(2026, 12, 5, 20, 0, tzinfo=BRT)
SUN_10H = datetime(2026, 12, 6, 10, 0, tzinfo=BRT)


@pytest.fixture(autouse=True)
def _clean_cache() -> None:
    cache.clear()


def _at(monkeypatch: pytest.MonkeyPatch, moment: datetime) -> None:
    monkeypatch.setattr(offhours, "current_time", lambda: moment)


def _heartbeat(client: Any) -> Any:
    return client.post(reverse("agent-v2-heartbeat"), data="{}", content_type="application/json")


def test_janela_vai_de_segunda_a_sabado_das_7h_as_20h() -> None:
    assert offhours.in_window(MON_10H) is True
    assert offhours.in_window(MON_06H59) is False
    assert offhours.in_window(MON_22H) is False
    assert offhours.in_window(SAT_19H59) is True
    assert offhours.in_window(SAT_20H) is False
    assert offhours.in_window(SUN_10H) is False


def test_portao_vem_desligado_e_nao_muda_nada(
    client: Any, monkeypatch: pytest.MonkeyPatch, django_assert_num_queries: Any
) -> None:
    _at(monkeypatch, MON_22H)
    assert offhours.agent_gate_closed() is False


@pytest.mark.django_db
def test_de_noite_o_agente_leva_503_sem_tocar_no_banco(
    client: Any, settings: Any, monkeypatch: pytest.MonkeyPatch, django_assert_num_queries: Any
) -> None:
    settings.OFFHOURS_GATE_ENABLED = True
    _at(monkeypatch, MON_22H)
    with django_assert_num_queries(0):
        response = _heartbeat(client)
    assert response.status_code == 503
    assert response["Retry-After"] == "300"
    assert response["Cache-Control"] == "no-store"


@pytest.mark.django_db
def test_na_janela_o_agente_passa_para_a_autenticacao(
    client: Any, settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings.OFFHOURS_GATE_ENABLED = True
    _at(monkeypatch, MON_10H)
    assert _heartbeat(client).status_code == 401


@pytest.mark.django_db
def test_com_o_portao_desligado_o_agente_passa_de_noite(
    client: Any, settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings.OFFHOURS_GATE_ENABLED = False
    _at(monkeypatch, MON_22H)
    assert _heartbeat(client).status_code == 401


@pytest.mark.django_db
def test_pareamento_do_agente_nunca_e_barrado(
    client: Any, settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings.OFFHOURS_GATE_ENABLED = True
    _at(monkeypatch, MON_22H)
    response = client.post(reverse("agent-v2-enroll"), data="{}", content_type="application/json")
    assert response.status_code != 503


@pytest.mark.django_db
def test_pessoa_usando_o_sistema_de_noite_reabre_o_agente_por_30_min(
    client: Any, settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings.OFFHOURS_GATE_ENABLED = True
    _at(monkeypatch, MON_22H)
    client.cookies[settings.SESSION_COOKIE_NAME] = "sessao-qualquer"
    client.get("/")
    assert _heartbeat(client).status_code == 401, "uso humano recente deixa o agente trabalhar"


@pytest.mark.django_db
def test_healthcheck_estatico_e_agente_nao_contam_como_uso_humano(
    client: Any, settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings.OFFHOURS_GATE_ENABLED = True
    _at(monkeypatch, MON_22H)
    client.cookies[settings.SESSION_COOKIE_NAME] = "sessao-qualquer"
    client.get("/api/v1/health/live/")
    client.get("/static/nada.css")
    assert _heartbeat(client).status_code == 503


def test_cache_fora_do_ar_nao_derruba_o_site_e_deixa_o_agente_passar(
    client: Any, settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    class _Broken:
        def get(self, *a: Any, **k: Any) -> None:
            raise ConnectionError("redis fora")

        set = add = get

    settings.OFFHOURS_GATE_ENABLED = True
    _at(monkeypatch, MON_22H)
    monkeypatch.setattr(offhours, "cache", _Broken())
    assert offhours.agent_gate_closed() is False, "sem como saber se há gente, o agente passa"
    assert offhours.skip_background("hub.refresh_nfse_facts", MON_22H.replace(minute=15)) is False


def test_tarefas_de_recuperacao_so_rodam_na_virada_da_hora_fora_do_expediente(
    settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings.OFFHOURS_GATE_ENABLED = True
    nome = "hub.refresh_nfse_facts"
    assert offhours.skip_background(nome, MON_22H.replace(minute=15)) is True
    assert offhours.skip_background(nome, MON_22H.replace(minute=30)) is True
    assert offhours.skip_background(nome, MON_22H.replace(minute=45)) is True
    assert offhours.skip_background(nome, MON_22H.replace(minute=0)) is False, "uma rodada por hora"
    assert offhours.skip_background(nome, MON_10H.replace(minute=15)) is False, (
        "na janela segue de 15 em 15"
    )
    assert offhours.skip_background(nome, SUN_10H.replace(minute=15)) is True, "domingo é fora"
    assert (
        offhours.skip_background("hub.generate_recurring_activities", MON_22H.replace(minute=15))
        is False
    ), "tarefa fora da lista nunca pula"


def test_gente_usando_o_sistema_mantem_as_tarefas_no_ritmo_normal(settings: Any) -> None:
    settings.OFFHOURS_GATE_ENABLED = True
    cache.set(offhours.HUMAN_KEY, 1, 60)
    assert offhours.skip_background("hub.refresh_nfse_facts", MON_22H.replace(minute=15)) is False


def test_tarefa_throttled_nao_executa_o_corpo_quando_deve_pular(
    settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    from config.celery import app

    chamadas: list[int] = []

    @app.task(name="teste.recuperacao_fora_do_expediente")
    def recuperacao() -> str:
        chamadas.append(1)
        return "rodou"

    settings.OFFHOURS_GATE_ENABLED = True
    monkeypatch.setattr(
        offhours, "THROTTLED_TASKS", frozenset({"teste.recuperacao_fora_do_expediente"})
    )
    _at(monkeypatch, MON_22H.replace(minute=15))
    assert recuperacao() is None
    assert chamadas == []
    _at(monkeypatch, MON_22H.replace(minute=0))
    assert recuperacao() == "rodou"
    _at(monkeypatch, MON_10H.replace(minute=15))
    assert recuperacao() == "rodou"
    assert chamadas == [1, 1]
