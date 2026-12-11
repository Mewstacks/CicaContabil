SELECT TOP 20001 i.codi_emp, i.codi_sai, i.parc_saip, i.vcto_saip, i.vlor_saip, i.vbru_saip, CAST(h.nume_sai AS VARCHAR(20)),
 h.dsai_sai, h.ddoc_sai, CAST(h.codi_cli AS INTEGER), LEFT(TRIM(CAST(c.nome_cli AS VARCHAR(250))), 150),
 LEFT(TRIM(CAST(c.cgce_cli AS VARCHAR(40))), 20), LEFT(TRIM(CAST(h.situacao_sai AS VARCHAR(20))), 10)
FROM bethadba.efsaidaspar i JOIN bethadba.efsaidas h ON h.codi_emp=i.codi_emp AND h.codi_sai=i.codi_sai
LEFT JOIN bethadba.efclientes c ON c.codi_emp=h.codi_emp AND c.codi_cli=h.codi_cli
WHERE i.codi_emp=? AND h.dsai_sai>=? AND h.dsai_sai<?
ORDER BY i.codi_emp, i.codi_sai, i.parc_saip
