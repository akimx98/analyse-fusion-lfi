select
    alliance_group,
    count(*) as n_communes,
    round(avg(n_listes_t2_total), 2) as moyenne_nb_listes_t2_total,
    round(avg(t2_is_duel) * 100, 2) as part_duels_pct,
    round(avg(t2_has_three_plus_lists) * 100, 2) as part_3_listes_ou_plus_pct,
    round(avg(delta_turnout_vs_t1), 2) as delta_participation_moyen_pts,
    round(avg(head_is_outgoing_mayor) * 100, 2) as part_tetes_sortantes_pct,
    round(avg(t1_left_count), 2) as moyenne_nb_listes_gauche_t1,
    round(avg(t1_left_fragmentation_margin_pct), 2) as fragmentation_moyenne_gauche_t1
from mart_left_lfi_contest_communes
where alliance_group in ('alliance_avec_lfi', 'alliance_sans_lfi')
group by 1
order by 1;
