# NHANES Download Notes

Some files failed to download. The downstream demo pipeline can still run with available files or synthetic demo fallback.

```csv
cycle,module,url,message
2003-2004,diabetes_questionnaire,https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2003/DataFiles/DIQ_C.XPT,<urlopen error EOF occurred in violation of protocol (_ssl.c:1129)>
2003-2004,glycohemoglobin,https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2003/DataFiles/GHB_C.XPT,HTTP Error 404: Not Found
2003-2004,glucose,https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2003/DataFiles/GLU_C.XPT,<urlopen error EOF occurred in violation of protocol (_ssl.c:1129)>
2003-2004,biochemistry,https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2003/DataFiles/BIOPRO_C.XPT,HTTP Error 404: Not Found
2003-2004,hdl_cholesterol,https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2003/DataFiles/HDL_C.XPT,HTTP Error 404: Not Found
2003-2004,total_cholesterol,https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2003/DataFiles/TCHOL_C.XPT,HTTP Error 404: Not Found
```

