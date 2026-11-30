WITH open_installments AS (
 SELECT i.codi_emp, i.codi_sai, i.parc_saip FROM bethadba.efsaidaspar i
 JOIN bethadba.efsaidas h ON h.codi_emp=i.codi_emp AND h.codi_sai=i.codi_sai
 WHERE i.codi_emp=? AND h.dsai_sai<? AND COALESCE((SELECT SUM(x.vpag_saip) FROM bethadba.efsaidaspag x
  WHERE x.codi_emp=i.codi_emp AND x.codi_sai=i.codi_sai AND x.parc_saip=i.parc_saip AND x.tipo_saip=1 AND x.pgto_saip<?),0)
  < COALESCE(NULLIF(i.vlor_saip,0), i.vbru_saip, 0)
)
SELECT TOP 50001 x.codi_emp, x.codi_sai, x.parc_saip, x.pgto_saip, x.tipo_saip, x.vpag_saip, x.nropag_saip
FROM bethadba.efsaidaspag x JOIN open_installments o ON o.codi_emp=x.codi_emp AND o.codi_sai=x.codi_sai AND o.parc_saip=x.parc_saip
WHERE x.pgto_saip<?
ORDER BY x.codi_emp, x.codi_sai, x.parc_saip, x.pgto_saip, x.tipo_saip, x.nropag_saip
