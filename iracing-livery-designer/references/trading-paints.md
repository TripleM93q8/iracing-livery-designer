# Installing and uploading to Trading Paints

Steps from the official help pages as of December 2026. Button names change, so if you can search the web, check them before giving them to the client. Replace `ID` with the client's Customer ID and `CAR` with the car's folder, and hand over ready commands.

`make_upload.py` writes the client's short steps in `steps.txt`, in Arabic or English. This file is for details and problems.

## 1. Installing in iRacing

Folder: `Documents\iRacing\paint\CAR`. iRacing creates it after the car is first opened.

| File | Name in the folder |
|---|---|
| Livery, number from the sim | `car_ID.tga` |
| Livery, number painted in | `car_num_ID.tga` |
| Spec map | `car_spec_ID.tga` |
| Team livery | `car_team_TEAMID.tga`, `car_spec_team_TEAMID.tga` |

```
python scripts/install_livery.py --folder CAR --id ID --car final/car_X.tga --spec final/car_spec_X.tga
```

The script backs up the old files and prints the backup's number; `--restore` brings them back. `--dry-run` shows what would happen without changing anything.

The client sees it in **Paint** with **Show Custom Paint**, or in Test Drive. In a session, `Ctrl+R` reloads the paint.

## 2. Preparing the spec map (MIP)

The site doesn't accept a spec map as TGA. The sim converts it:

1. Put `car_spec_ID.tga` in the car's folder.
2. Open the car in the sim: Paint with Show Custom Paint, or Test Drive.
3. `car_spec_ID.mip` appears in the same folder.
4. **Check that it is newer than the TGA.** A MIP being there isn't enough, it may belong to an old livery:

```
python scripts/install_livery.py --folder CAR --id ID --check-mip
```

Not renewed? Turn Show Custom Paint off and on, then `Ctrl+R` on track, then restart iRacing.

## 3. Uploading

1. Sign in at [tradingpaints.com](https://www.tradingpaints.com) and link the iRacing account.
2. **My Paints**, and choose the car with the same model and year.
3. Upload `car_X.tga` (24-bit TGA or PNG, 1024 or 2048).
4. Number type: **Sim-Stamped Number** if the sim places it. **Custom Number** if painted, which needs Pro.
5. Who can use it: **Just Me** for personal use. **Community** shares it with everyone in the Showroom.
6. Under **Paint Options** choose **Add spec map** and upload the `.mip`.

## 4. After uploading

- Move `car_spec_ID.tga` out of the sim's folder. If it stays, iRacing rebuilds the MIP from it on every launch even when the livery on the site changes. The original is safe in `final`.
- Install [Trading Paints Downloader](https://www.tradingpaints.com/install) and keep it running while driving. People without it don't see the livery.
- Make sure the new livery is the one selected for the car in My Paints, or the Downloader puts the old one over it.
- Every livery change needs a new upload. Re-upload the spec map only if it changed.

**Team:** once registered in iRacing, the team appears in My Paints under Teams (it can take a day), and the team owner uploads the livery once for everyone.

**Sharing publicly:** the work must be original or have permission, and preview images must be shots from iRacing or its viewer, not generated ones. Logos without permission break the rules, so suggest a version without them.

## Known problems

| Problem | Fix |
|---|---|
| Car is all black | The file is 32-bit, save it as 24-bit. Turn on 2048 paint textures and restart the sim |
| Spec map not visible | Shader Quality at Medium or higher, and Shadow Maps on |
| A different livery shows | Check the selection in My Paints; the Downloader may have replaced the file |
| Finish belongs to the old design | The MIP is old, redo section 2 |
| Colours look dark | Too metallic: lower it or lighten the colour |
| Number missing in Test Drive | A setting hides the car number; the livery is fine |
| Number over text | Move the text out of the number areas in `guide.png` |

Sources: [spec map file](https://help.tradingpaints.com/painting/how-do-i-create-a-spec-map-file-for-use-in-iracing/) · [Showroom](https://help.tradingpaints.com/showroom/how-do-i-submit-my-work-to-the-showroom/) · [team paint](https://help.tradingpaints.com/painting/how-do-i-assign-a-team-paint/) · [black car](https://help.tradingpaints.com/downloader/troubleshooting-all-black-custom-paints/) · [spec channels](https://www.iracing.com/custom-paint-textures/) · [iRacing policy](https://ir-core-sites.iracing.com/members/pdfs/20240926-iRacing_Custom_Paint_Policy_dated_Sept_09_2024.pdf) · [Trading Paints rules](https://tradingpaints.com/handbook)
