WITH open_installments AS (
 SELECT i.codi_emp, i.codi_sai, i.parc_saip FROM bethadba.efsaidaspar i
 JOIN bethadba.efsaidas h ON h.codi_emp=i.codi_emp AND h.codi_sai=i.codi_sai
 WHERE i.codi_emp=? AND h.dsai_sai<? AND COALESCE((SELECT SUM(x.vpag_saip) FROM bethadba.efsaidaspag x
  WHERE x.codi_emp=i.codi_emp AND x.codi_sai=i.codi_sai AND x.parc_saip=i.parc_saip AND x.tipo_saip=1 AND x.pgto_saip<?),0)
  < COALESCE(NULLIF(i.vlor_saip,0), i.vbru_saip, 0)
)
SELECT TOP 20001 i.codi_emp, i.codi_sai, i.parc_saip, i.vcto_saip, i.vlor_saip, i.vbru_saip, i.numero_titulo_saip
FROM bethadba.efsaidaspar i JOIN open_installments o ON o.codi_emp=i.codi_emp AND o.codi_sai=i.codi_sai AND o.parc_saip=i.parc_saip
ORDER BY i.codi_emp, i.codi_sai, i.parc_saip
