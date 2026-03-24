with base as (
    select
        broad_lfi_group,
        commune_level_left_unique_t2,
        alliance_group,
        pct_exprimes_t2,
        gagnante_t2,
        delta_vs_t1_total_left
    from mart_left_lfi_contest_communes
),
all_left as (
    select
        'toutes les communes avec gauche au t2' as univers,
        broad_lfi_group as groupe,
        count(*) as n_communes,
        round(avg(pct_exprimes_t2), 2) as moyenne_pct_exprimes_t2,
        round(avg(gagnante_t2) * 100, 2) as taux_victoire_pct,
        round(avg(delta_vs_t1_total_left), 2) as delta_moyen_vs_t1_total_left
    from base
    group by 1, 2
),
unique_left as (
    select
        'communes avec une seule gauche au t2' as univers,
        broad_lfi_group as groupe,
        count(*) as n_communes,
        round(avg(pct_exprimes_t2), 2) as moyenne_pct_exprimes_t2,
        round(avg(gagnante_t2) * 100, 2) as taux_victoire_pct,
        round(avg(delta_vs_t1_total_left), 2) as delta_moyen_vs_t1_total_left
    from base
    where commune_level_left_unique_t2 = 1
    group by 1, 2
),
explicit_left as (
    select
        'alliances explicites seulement' as univers,
        alliance_group as groupe,
        count(*) as n_communes,
        round(avg(pct_exprimes_t2), 2) as moyenne_pct_exprimes_t2,
        round(avg(gagnante_t2) * 100, 2) as taux_victoire_pct,
        round(avg(delta_vs_t1_total_left), 2) as delta_moyen_vs_t1_total_left
    from base
    where alliance_group in ('alliance_avec_lfi', 'alliance_sans_lfi')
    group by 1, 2
)
select * from all_left
union all
select * from unique_left
union all
select * from explicit_left;
