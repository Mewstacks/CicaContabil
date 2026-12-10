"""D-497: OFX com movimentos fora do período que ele declara é recusado com mensagem clara."""

from apps.hub.reconciliation import ofx_period_mismatch


def _ofx(start: str, end: str, posted: str) -> bytes:
    return (
        "OFXHEADER:100\nDATA:OFXSGML\nVERSION:102\n\n<OFX><BANKMSGSRSV1><STMTTRNRS><STMTRS>"
        "<CURDEF>BRL<BANKACCTFROM><BANKID>104<BRANCHID>1234<ACCTID>5678</BANKACCTFROM>"
        f"<BANKTRANLIST><DTSTART>{start}<DTEND>{end}"
        f"<STMTTRN><TRNTYPE>DEBIT<DTPOSTED>{posted}<TRNAMT>-10.00<FITID>1<MEMO>TARIFA</STMTTRN>"
        "</BANKTRANLIST><LEDGERBAL><BALAMT>0<DTASOF>20261130</LEDGERBAL>"
        "</STMTRS></STMTTRNRS></BANKMSGSRSV1></OFX>"
    ).encode()


def test_movements_inside_the_declared_period_pass():
    assert ofx_period_mismatch(_ofx("20261101", "20261130", "20261115")) == ""


def test_movements_in_another_year_are_refused():
    message = ofx_period_mismatch(_ofx("20261101", "20261130", "20251115"))
    assert "01/11/2026 a 30/11/2026" in message and "15/11/2025" in message
    assert "nada foi importado" in message


def test_unreadable_file_is_left_to_the_importer():
    assert ofx_period_mismatch(b"nao e ofx") == ""
