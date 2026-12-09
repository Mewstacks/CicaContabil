SELECT TOP 20001 p.codi_emp, p.codi_sai, p.parc_saip, p.pgto_saip, p.tipo_saip, p.vpag_saip, p.nropag_saip,
 CAST(h.nume_sai AS VARCHAR(20)), h.dsai_sai, CAST(h.codi_cli AS INTEGER), LEFT(TRIM(CAST(c.nome_cli AS VARCHAR(250))), 150)
FROM bethadba.efsaidaspag p JOIN bethadba.efsaidas h ON h.codi_emp=p.codi_emp AND h.codi_sai=p.codi_sai
LEFT JOIN bethadba.efclientes c ON c.codi_emp=h.codi_emp AND c.codi_cli=h.codi_cli
WHERE p.codi_emp=? AND p.pgto_saip>=? AND p.pgto_saip<?
ORDER BY p.codi_emp, p.codi_sai, p.parc_saip, p.pgto_saip, p.tipo_saip, p.nropag_saip
