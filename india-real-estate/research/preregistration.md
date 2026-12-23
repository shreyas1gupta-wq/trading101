# Indian cross-section check: plan written before seeing the city dataset
Written 23 Dec 2026, 15:45 UTC. Outcome data seen beforehand: the NHB / IIT Kanpur ranking of 50 cities by nominal price growth 2013-2024 (published in Jan 2026).

Outcome: rank of 50 cities by yearly price growth 2013-2024 (NHB report, Table 6 order; exact values where the text gives them).
Units: up to 50 cities, one window of 11 years. This can support or weaken a hypothesis, not prove a 30-year edge.

Predictors, all measured at or before 2011-2013, with the sign expected in advance:
| # | Predictor | Expected sign | Why |
|---|---|---|---|
| H1 | Graduates as % of people, Census 2011 | + | skilled-city literature |
| H2a | White-collar share of workers | + | the user's claim |
| H2b | Manufacturing / blue-collar share | - or 0 | US and UK deindustrialisation |
| H3 | Population growth 2001-2011 | small + | demand, but supply can absorb it |
| H4 | Income level (bank deposits per head or district income) | 0 or - | convergence |
| H5 | Night-light growth 2000-2012 | + | city GDP growth proxy |
| H6 | Undevelopable land share (sea, water, slope) | + | Saiz |
| H7 | Starting price level or price-to-income | - | mean reversion |
| H8 | Price growth 2007-2013 (old NHB series, 26 cities) | - | mean reversion |

Not pre-registered, noticed after seeing the ranking, so exploratory only:
| E1 | State capital | + | 8 of the top 14 are capitals |
| E2 | Satellite of a bigger metro | - | Navi Mumbai, Bhiwadi, Faridabad near the bottom |

Rules: Spearman rank correlation with a bootstrap range; the same test with NCR and Mumbai-region satellites dropped; one simple equal-weight composite of H1, H5, H6 minus H7, chosen now; leave-one-state-out; report every test run, including failures. With 50 cities a correlation must exceed about 0.28 to stand out from noise at the 5% level, and with 8 tests about one in three such studies shows at least one false winner.
