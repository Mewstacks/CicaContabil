WITH open_installments AS (
 SELECT i.codi_emp, i.codi_ent, i.parc_entp FROM bethadba.efentradaspar i
 JOIN bethadba.efentradas h ON h.codi_emp=i.codi_emp AND h.codi_ent=i.codi_ent
 WHERE i.codi_emp=? AND h.dent_ent<? AND COALESCE((SELECT SUM(x.vpag_entp) FROM bethadba.efentradaspag x
  WHERE x.codi_emp=i.codi_emp AND x.codi_ent=i.codi_ent AND x.parc_entp=i.parc_entp AND x.tipo_entp=1 AND x.pgto_entp<?),0)
  < COALESCE(NULLIF(i.vlor_entp,0), i.vbru_entp, 0)
)
SELECT TOP 50001 x.codi_emp, x.codi_ent, x.parc_entp, x.pgto_entp, x.tipo_entp, x.vpag_entp, x.nropag_entp
FROM bethadba.efentradaspag x JOIN open_installments o ON o.codi_emp=x.codi_emp AND o.codi_ent=x.codi_ent AND o.parc_entp=x.parc_entp
WHERE x.pgto_entp<?
ORDER BY x.codi_emp, x.codi_ent, x.parc_entp, x.pgto_entp, x.tipo_entp, x.nropag_entp
