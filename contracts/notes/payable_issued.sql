SELECT TOP 20001 i.codi_emp, i.codi_ent, i.parc_entp, i.vcto_entp, i.vlor_entp, i.vbru_entp, CAST(h.nume_ent AS VARCHAR(20)),
 h.dent_ent, h.ddoc_ent, CAST(h.codi_for AS INTEGER), LEFT(TRIM(CAST(c.nome_for AS VARCHAR(250))), 150),
 LEFT(TRIM(CAST(c.cgce_for AS VARCHAR(40))), 20), LEFT(TRIM(CAST(h.situacao_ent AS VARCHAR(20))), 10)
FROM bethadba.efentradaspar i JOIN bethadba.efentradas h ON h.codi_emp=i.codi_emp AND h.codi_ent=i.codi_ent
LEFT JOIN bethadba.effornece c ON c.codi_emp=h.codi_emp AND c.codi_for=h.codi_for
WHERE i.codi_emp=? AND h.dent_ent>=? AND h.dent_ent<?
ORDER BY i.codi_emp, i.codi_ent, i.parc_entp
