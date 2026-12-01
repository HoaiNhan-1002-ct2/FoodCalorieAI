# FoodCalorieAI - System Test Report

## Automated tests

| Group | Total | Passed | Failed |
|---|---:|---:|---:|
| Authentication | 10 | 10 | 0 |
| Security and authorization | 22 | 22 | 0 |
| User profile | 8 | 8 | 0 |
| Nutrition diary | 10 | 10 | 0 |
| Nutrition goals | 7 | 7 | 0 |
| Analysis history | 5 | 5 | 0 |
| Administration | 8 | 8 | 0 |
| Nutrition and system | 7 | 7 | 0 |
| Schema validation | 4 | 4 | 0 |
| AI pipeline | 40 | 40 | 0 |
| **TOTAL** | **121** | **121** | **0** |

![Test results](test_results.png)

## Manual production regression

- Total: 12
- Passed: 12
- Failed: 0
- Source: User-confirmed manual testing.

## AI pipeline

| Metric | Value |
|---|---:|
| total_tests | 40 |
| passed | 40 |
| failed | 0 |
| image_count | 30 |
| image_passed | 30 |
| no_food_images | 4 |
| single_food_images | 11 |
| multiple_food_images | 15 |
| repeated_class_images | 9 |
| mean_response_ms | 201.55 |
| median_response_ms | 110.09 |
| p95_response_ms | 846.25 |
| min_response_ms | 63.17 |
| max_response_ms | 951.62 |

![Detection distribution](ai_detection_distribution.png)

![Response time](ai_response_time.png)

## Frontend optimization

| Metric | Before | After | Unit |
|---|---:|---:|---|
| Main JavaScript | 955.16 | 270.13 | kB |
| Main JavaScript gzip | 282.45 | 84.84 | kB |
| Main CSS | 121.03 | 68.06 | kB |
| Main CSS gzip | 20.89 | 12.67 | kB |
| Lint warnings | 14 | 6 | warnings |
| Lint errors | 0 | 0 | errors |
| JavaScript chunks | 1 | 12 | chunks |
| Build time | 1.44 | 1.22 | seconds |

![Frontend optimization](frontend_optimization.png)

## Limitations

- Test pass rate is not AI accuracy.
- Four food images had no detections.
- Per-food mass allocation lacks measured ground truth.
- API timing excludes network and browser rendering.
- Six lint warnings remain.
- Admin chunk remains above 500 kB.
- Frontend reduction refers to entry bundles.
- Manual regression is user-confirmed, not automated.

## Conclusion

All 121 automated tests passed within the tested scope.
All 12 manual production regression checks were confirmed.
The production build completed successfully.
These results do not establish perfect AI accuracy or security.
