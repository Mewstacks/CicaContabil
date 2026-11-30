WITH open_installments AS (
 SELECT i.codi_emp, i.codi_sai, i.parc_saip FROM bethadba.efsaidaspar i
 JOIN bethadba.efsaidas h ON h.codi_emp=i.codi_emp AND h.codi_sai=i.codi_sai
 WHERE i.codi_emp=? AND h.dsai_sai<? AND COALESCE((SELECT SUM(x.vpag_saip) FROM bethadba.efsaidaspag x
  WHERE x.codi_emp=i.codi_emp AND x.codi_sai=i.codi_sai AND x.parc_saip=i.parc_saip AND x.tipo_saip=1 AND x.pgto_saip<?),0)
  < COALESCE(NULLIF(i.vlor_saip,0), i.vbru_saip, 0)
), open_parties AS (
 SELECT DISTINCT h.codi_emp, h.codi_cli FROM bethadba.efsaidas h
 JOIN open_installments o ON o.codi_emp=h.codi_emp AND o.codi_sai=h.codi_sai
)
SELECT TOP 20001 c.codi_emp, CAST(c.codi_cli AS INTEGER), LEFT(TRIM(CAST(c.nome_cli AS VARCHAR(250))), 150),
 LEFT(TRIM(CAST(c.cgce_cli AS VARCHAR(40))), 20)
FROM bethadba.efclientes c JOIN open_parties o ON o.codi_emp=c.codi_emp AND o.codi_cli=c.codi_cli
ORDER BY c.codi_emp, c.codi_cli
