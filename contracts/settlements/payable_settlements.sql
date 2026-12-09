SELECT TOP 20001 p.codi_emp, p.codi_ent, p.parc_entp, p.pgto_entp, p.tipo_entp, p.vpag_entp, p.nropag_entp,
 CAST(h.nume_ent AS VARCHAR(20)), h.dent_ent, CAST(h.codi_for AS INTEGER), LEFT(TRIM(CAST(c.nome_for AS VARCHAR(250))), 150)
FROM bethadba.efentradaspag p JOIN bethadba.efentradas h ON h.codi_emp=p.codi_emp AND h.codi_ent=p.codi_ent
LEFT JOIN bethadba.effornece c ON c.codi_emp=h.codi_emp AND c.codi_for=h.codi_for
WHERE p.codi_emp=? AND p.pgto_entp>=? AND p.pgto_entp<?
ORDER BY p.codi_emp, p.codi_ent, p.parc_entp, p.pgto_entp, p.tipo_entp, p.nropag_entp
