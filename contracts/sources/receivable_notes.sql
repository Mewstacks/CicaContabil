WITH open_installments AS (
 SELECT i.codi_emp, i.codi_sai, i.parc_saip FROM bethadba.efsaidaspar i
 JOIN bethadba.efsaidas h ON h.codi_emp=i.codi_emp AND h.codi_sai=i.codi_sai
 WHERE i.codi_emp=? AND h.dsai_sai<? AND COALESCE((SELECT SUM(x.vpag_saip) FROM bethadba.efsaidaspag x
  WHERE x.codi_emp=i.codi_emp AND x.codi_sai=i.codi_sai AND x.parc_saip=i.parc_saip AND x.tipo_saip=1 AND x.pgto_saip<?),0)
  < COALESCE(NULLIF(i.vlor_saip,0), i.vbru_saip, 0)
), open_notes AS (SELECT DISTINCT codi_emp, codi_sai FROM open_installments)
SELECT TOP 20001 h.codi_emp, h.codi_sai, CAST(h.nume_sai AS VARCHAR(20)), LEFT(TRIM(CAST(h.seri_sai AS VARCHAR(20))), 10),
 h.dsai_sai, h.ddoc_sai, CAST(h.codi_cli AS INTEGER), LEFT(TRIM(CAST(h.situacao_sai AS VARCHAR(20))), 10)
FROM bethadba.efsaidas h JOIN open_notes o ON o.codi_emp=h.codi_emp AND o.codi_sai=h.codi_sai
ORDER BY h.codi_emp, h.codi_sai
