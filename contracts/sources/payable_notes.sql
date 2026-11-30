WITH open_installments AS (
 SELECT i.codi_emp, i.codi_ent, i.parc_entp FROM bethadba.efentradaspar i
 JOIN bethadba.efentradas h ON h.codi_emp=i.codi_emp AND h.codi_ent=i.codi_ent
 WHERE i.codi_emp=? AND h.dent_ent<? AND COALESCE((SELECT SUM(x.vpag_entp) FROM bethadba.efentradaspag x
  WHERE x.codi_emp=i.codi_emp AND x.codi_ent=i.codi_ent AND x.parc_entp=i.parc_entp AND x.tipo_entp=1 AND x.pgto_entp<?),0)
  < COALESCE(NULLIF(i.vlor_entp,0), i.vbru_entp, 0)
), open_notes AS (SELECT DISTINCT codi_emp, codi_ent FROM open_installments)
SELECT TOP 20001 h.codi_emp, h.codi_ent, CAST(h.nume_ent AS VARCHAR(20)), LEFT(TRIM(CAST(h.seri_ent AS VARCHAR(20))), 10),
 h.dent_ent, h.ddoc_ent, CAST(h.codi_for AS INTEGER), LEFT(TRIM(CAST(h.situacao_ent AS VARCHAR(20))), 10)
FROM bethadba.efentradas h JOIN open_notes o ON o.codi_emp=h.codi_emp AND o.codi_ent=h.codi_ent
ORDER BY h.codi_emp, h.codi_ent
