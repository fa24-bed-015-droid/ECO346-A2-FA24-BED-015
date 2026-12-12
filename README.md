# ECO346 Assignment 2 — FA24-BED-015 (Section A)

Focus country: Egypt (EGY). Other countries: Colombia, Sweden, Botswana, Albania, plus Pakistan as benchmark.
Language: Python. Run `python code/analysis.py` from the repo root; it reads the three course CSVs from GitHub and writes all figures to `figures/`.
Checks: 137 countries in the cross-section, 141 in the panel.

## Question 1
Figure: `figures/fig1_slopegraph.svg`

**World ranks of Egypt:** I1 = 92, I2 = 90, I3 = 103 (out of 137).

Changing the formula mattered much less than changing the indicators. Between I1 and I2 the average move for my six countries was under two places, while adding women's labour force participation (I1 to I3) moved them by about six. The first five indicators are strongly correlated with one another (rank correlations of roughly 0.7 to 0.9), so a country that is good on one is good on all, and the arithmetic and geometric means order countries almost the same way. Women's participation is almost uncorrelated with them, so it brings genuinely new information: Egypt scores only 0.18 on it and falls 11 places. Caveat: a league table shows order, not distance, and it depends on the chosen goalposts and indicators, so a rank is not a verdict on a country.

## Question 2
Figures: `figures/fig2a_heatmap.svg`, `figures/fig2b_profiles.svg`

**Least correlated indicator:** lfp_female (female labour force participation).

(i) Women's participation has rank correlations close to zero with every other indicator (average absolute value about 0.04), while the others sit between roughly 0.55 and 0.7 on average. An index that includes it adds a separate dimension, so it can reshuffle ranks, but it is no longer a measure of one common "development" factor. (ii) Egypt departs from the pattern. It scores 0.75 to 0.89 on income, life expectancy, child survival and internet, yet only 0.18 on women's participation, far below Botswana at 0.63 with a similar income score. (iii) I used small multiples: each country gets its own panel, so the shape of one profile is easy to read and compare with the world median tick. Comparing exact values across countries is harder than on one shared plot.

## Question 3
Figure: `figures/fig3_egypt_four_views.svg`

**Base year:** 1950. **Average annual growth rate, 1950–2022:** 3.07%.

(i) The log axis gives the truer picture. On a linear axis the same percentage growth looks like acceleration because the same rate means larger absolute gains, whereas on a log axis a constant growth rate is a straight line and slopes can be compared across periods. (ii) I chose 1950 because it is the first year of the sample, so the index reads as total growth since the start. A later base year, such as 1978, would make earlier years look small and change how large the gains appear. (iii) The centred 5-year moving average needs two observations on each side, so it stops in 2020 and cannot show 2021–2022. The HP trend uses the whole sample and keeps going to 2022, but its end-points are less reliable.

## Question 4
Figures: `figures/fig4a_spaghetti.svg`, `figures/fig4b_event_time.svg`, `figures/fig4c_sigma.svg`

**Doubling year of Egypt:** 1978. **SD of log GDP per capita across my six countries:** 1.07 in 1950 and 0.69 in 2022 (sample SD, n−1).

(i) My six countries converged overall: the spread first rose until the mid-1960s, then fell from 1.07 in 1950 to 0.69 in 2022, helped by fast growth in Botswana and Albania. The world as a whole went the other way, with the spread across all 141 countries rising from about 0.94 to 1.27, so there was no global convergence. (ii) Figure 4b lines countries up by the number of years since they doubled, so I can compare speed after the same starting point; Figure 4a mixes all calendar years and hides this. (iii) Six countries is a small, hand-picked group, and Botswana's fast growth from a very low start drives much of the result. A different group could give the opposite conclusion, so this says nothing general about convergence.
