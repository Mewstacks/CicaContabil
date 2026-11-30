WITH open_installments AS (
 SELECT i.codi_emp, i.codi_ent, i.parc_entp FROM bethadba.efentradaspar i
 JOIN bethadba.efentradas h ON h.codi_emp=i.codi_emp AND h.codi_ent=i.codi_ent
 WHERE i.codi_emp=? AND h.dent_ent<? AND COALESCE((SELECT SUM(x.vpag_entp) FROM bethadba.efentradaspag x
  WHERE x.codi_emp=i.codi_emp AND x.codi_ent=i.codi_ent AND x.parc_entp=i.parc_entp AND x.tipo_entp=1 AND x.pgto_entp<?),0)
  < COALESCE(NULLIF(i.vlor_entp,0), i.vbru_entp, 0)
), open_parties AS (
 SELECT DISTINCT h.codi_emp, h.codi_for FROM bethadba.efentradas h
 JOIN open_installments o ON o.codi_emp=h.codi_emp AND o.codi_ent=h.codi_ent
)
SELECT TOP 20001 c.codi_emp, CAST(c.codi_for AS INTEGER), LEFT(TRIM(CAST(c.nome_for AS VARCHAR(250))), 150),
 LEFT(TRIM(CAST(c.cgce_for AS VARCHAR(40))), 20)
FROM bethadba.effornece c JOIN open_parties o ON o.codi_emp=c.codi_emp AND o.codi_for=c.codi_for
ORDER BY c.codi_emp, c.codi_for
