# Pilot 5.5 on Bench2Drive 0.0.3

21 December 2026 · SENSORS track · Two local simulation runs

Pilot 5.5 averaged **97.85 driving score (DS)** and **93.86% success** across two complete runs of the same 220 routes. The controller uses pretrained LEAD TFv6 networks. Development included benchmark routes and earlier full evaluations. This study measures repeatability on the development suite. It does not establish generalization to unseen routes, traffic seeds or real driving.

| Evaluation | DS | Successful drives | Success rate | Mean completion | Collision events | Mean ability |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [First](first/routes.csv) | 97.81470 | 206/220 | 93.64% | 99.21% | 7 | 91.72% |
| [Repeat](repeat/routes.csv) | 97.88256 | 207/220 | 94.09% | 99.50% | 9 | 93.88% |

The [community leaderboard](https://github.com/autonomousvision/Bench2Drive-Leaderboard) listed [ActionTTT](https://arxiv.org/abs/2612.11112) at 97.07 DS and 89.6% success when checked on 21 December. Our mean is about 0.78 DS higher. We used the arithmetic mean across both runs to avoid selecting the better result. The comparison uses self-reported numbers from different systems. We did not run ActionTTT on this machine or obtain an independent ranking.

## How consistent were the two runs?

Of 220 route IDs, 198 succeeded twice, eight succeeded only in the first run, nine succeeded only in the repeat, and five were unsuccessful twice. See the [side-by-side results](paired.csv) and [route IDs by outcome](comparison.json). The 0.068-point difference in overall DS conceals 17 changes in route success.

| Route | Scenario | Outcome in both runs |
| --- | --- | --- |
| 2115 | Unsignalized right turn | Vehicle contact |
| 2790 | Invading turn | Outside route lanes |
| 3666 | Unsignalized right turn | Environment contact |
| 23670 | Highway exit | Vehicle contact |
| 23918 | Interurban traffic | Route deviation despite 100 DS |

The first run recorded six vehicle contacts and one environment contact. The repeat recorded eight vehicle contacts and one environment contact. Neither recorded pedestrian collisions or red-light infractions. Both time limits reached during the repeat, on 2204 and 2903, remain in the data. The higher score on the repeat coincided with more collisions.

## Policy

The controller averages the predicted paths and speed logits of three frozen [LEAD TFv6 RegNetY-032 networks](https://huggingface.co/ln2697/tfv6/tree/2b3173e7af78392d4472c53cf2e1c2b003b53105/tfv6_regnety032). It decodes target speed and obtains the initial steering, throttle and brake commands from [LEAD](https://github.com/autonomousvision/lead/tree/730bc1a2f44d5f28312dd55f0ca958e94a24c038). We did no additional training or weight tuning.

Inputs include four cameras with a rear view, two LiDARs, four radars, GNSS, IMU, speed and the standard downsampled navigation plan. The agent discards the dense plan. The evaluator logs simulator telemetry after each decision for scoring. The policy uses sensor observations for traffic and obstacle decisions.

Controller adjustments address starting from rest, side clearance, visibility, crossing traffic, traffic signals and emergency vehicles. Pilot 5.5 detects alternating light patterns behind the car and estimates gaps with radar. It can change speed while preparing to yield, including overriding a network brake command. Subsequent checks can brake for pedestrians near turns and parked cars. These experimental controls are for simulation only.

## Protocol and interruption

Both runs used [Bench2Drive 0.0.3](https://github.com/Thinklab-SJTU/Bench2Drive/tree/2645714eb1f3a100217928dd113093cae0779f36) on Windows, CARLA 0.9.15 at 20 Hz, Traffic Manager seed 0, XML route order and a fresh world for each route. A Windows wrapper connected the evaluator to an existing server, supplied the XML parser and recorded metric data. The evaluator handled sensor validation, scenarios and route statistics. The runs shared the same 78 input hashes and launch settings. Each completed batch of 20 routes reused network weights and a CUDA graph, with fresh per-route controller state.

During the repeat, a Traffic Manager connection failed while loading the world for route 24041, the first route of batch eight. The [startup record](startup_failure.json) has zero simulated time, zero route length, no sensors and an ineligible crash status. We archived it and restarted the server at that batch boundary. All 140 earlier drives were retained. No scored driving failures were retried. Each run contains exactly one driven result per route.

All 880 sampled comparisons per run against the LEAD reference passed before controller adjustments. LiDAR histogram checks matched on 4,644 samples in the first run and 4,680 in the repeat. These checks cover sampled computations. Simulator timing and traffic can vary across runs.

## Verify the scores

Extract the entire archive. From its root, run both commands with Python 3.10 or newer.

```text
python first/verify.py
python repeat/verify.py
```

Optionally pass the [original XML](https://github.com/Thinklab-SJTU/Bench2Drive/blob/2645714eb1f3a100217928dd113093cae0779f36/leaderboard/data/bench2drive220.xml) as the first argument to each command. The checkers verify file hashes, route coverage, DS, success rate and collisions from the merged records. Following the [upstream scorer](https://github.com/Thinklab-SJTU/Bench2Drive/blob/2645714eb1f3a100217928dd113093cae0779f36/tools/merge_route_json.py), DS averages the 220 composed scores. A success requires Completed or Perfect status and no infractions except minimum-speed entries.

The [first](first/verified.json) and [repeat](repeat/verified.json) summaries also include efficiency and smoothness. [First](first/merged_ability.json) and [repeat](repeat/merged_ability.json) ability scores use the benchmark calculation with local CARLA OpenDRIVE maps. The archive supports auditing saved scores. Rerunning the simulation and recalculating auxiliary metrics require software, weights, maps and telemetry outside this archive.
