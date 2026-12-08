# RC119 — MacBook rendering retest

1. Stop the existing preview with Control+C. Extract the RC119 ZIP separately, then run `bash Install-RC119.command --no-source-setup --start` in that extracted folder. Keep the existing Chrome profile and preview address.
2. Confirm the header says RC119. Search KLCC. The 3D buildings and 3D terrain controls should be beside zoom. Blue means enabled. Open 3D status to check coverage or provider errors.
3. Turn buildings on: verify visible extrusion (not just pitch). Enable terrain; then toggle each independently. Try a hillier area for terrain relief.
4. For downloaded maps, open the saved area and use its existing map-side 3D controls. Detailed building data and saved elevation tiles are needed.
5. Send screenshots for failures, including the 3D status. Actual rendering and downloaded browser storage have not been verified by simulated tests.
