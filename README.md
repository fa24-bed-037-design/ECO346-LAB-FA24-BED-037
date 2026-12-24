# ECO346 Lab Exam, Part II: FA24-BED-037

**Course:** Data Visualization Techniques for Economists (ECO346), Fall 2026
**Registration number:** FA24-BED-037, so N = 37
**Focus country:** k = 37, China (CHN)
**Focus district:** k = 37, Chakwal (code 205, Punjab)
**My changes:** W1, an earlier year (37 is odd), and D1, a stricter threshold (37 mod 3 = 1)

> I rebuilt this repository after the exam (24 Dec 2026) for my own record. It is not the version I submitted in the exam.

**Language:** Python. Run from this folder:

```
pip install geopandas pandas matplotlib mapclassify
python code/w1_earlier_year.py
python code/d1_stricter_threshold.py
```

All data is read straight from the course repository.

## Q12. Predictions (made before running any code)

**W1, 2018 instead of 2023:** China's share will be lower in 2018, because its solar power grew a lot after 2018. The number of map units with a value should stay about the same, because most countries have data in both years.

**D1, fies_raw ≥ 5 instead of ≥ 4:** Chakwal's share will fall, because households with exactly 4 items stop counting. Its class will probably go down, but not for sure, because the Fisher-Jenks breaks are worked out again from the new shares and also move down.

## Q13. World change W1: an earlier year

| Item | Result |
|---|---|
| Map units with a 2018 value (best key, ISO_A3_EH) | **171** (169 in 2023) |
| China, 2018 | **2.5%** (2.469) |
| China, 2023 | 6.2% (6.177) |
| Map units with a value in 2018 but not 2023 | Ukraine, Lesotho |

Both maps use the same classes (0 to 1, 1 to 5, 5 to 10, 10 to 20, 20 to 40%), so a color means the same value on both.

![2018 and 2023](figures/w1_solar_2018_vs_2023.svg)

**Prediction against result.** I was right that China's share was lower in 2018: 2.5% against 6.2% in 2023. What I missed is the coverage. 171 map units have a 2018 value, two more than the 169 in 2023, because Ukraine and Lesotho have data for 2018 but not for 2023. Chapter 7 idea: joining data to boundaries (Section 7.4). A unit with no match is just left gray, with no error, so the anti-join has to be checked again for every year. Both maps also share one set of breaks, as Section 7.6 asks for maps that are compared.

## Q14. District change D1: a stricter threshold

| Item | fies_raw ≥ 4 (Assignment 4) | fies_raw ≥ 5 |
|---|---|---|
| Fisher-Jenks breaks (top of each class) | 7.5, 14.8, 23.0, 32.0, 58.8 | **3.9, 8.7, 15.5, 28.6, 49.9** |
| Lowest district | 0.7 | 0.0 |
| Districts in each class | 34, 44, 31, 12, 5 | 43, 42, 25, 14, 2 |
| Chakwal share | 8.6% | **1.4%** |
| Chakwal class | 2 | **1** |
| All surveyed districts | 12.9% | 7.3% |

Gilgit-Baltistan, Azad Jammu and Kashmir and the five unsurveyed Balochistan districts are gray and labeled "Not surveyed". Hatched districts have fewer than 50 households.

![FIES 4 and FIES 5](figures/d1_fies4_vs_fies5_fisher_jenks.svg)

**Prediction against result.** I was right about the direction. Chakwal's share fell and its class went down from 2 to 1. But it fell much more than I expected, from 8.6% to 1.4%, because 12 of its 14 food-insecure households had a score of exactly 4. The breaks moved down too, with the top of class 1 going from 7.5 to 3.9, and 23 of the 126 districts went up a class. Chapter 7 idea: classification schemes (Section 7.6). Fisher-Jenks breaks follow the clusters in the data, so they change whenever the data change, and two maps classified this way cannot be compared.
