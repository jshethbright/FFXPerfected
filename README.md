# FFXPerfected

A setup guide for **Final Fantasy X HD Remaster on Windows Steam** with Japanese voices, English text, high-resolution textures, PS2-style faces, high frame rates, and optional HDR.

Start with [the Windows Steam release](https://store.steampowered.com/app/359870/FINAL_FANTASY_XX2_HD_Remaster/). The full texture and movie setup used about **141 GiB** on disk with NTFS texture compression disabled. Allow extra room for the downloaded archives during installation.

## Downloads

| Component | What to get |
| --- | --- |
| File and module loader | [External File Loader 1.2.0](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/150?tab=files&show_file=1473) |
| Base 4K textures and UI | [FFX Re-Remastered 4.0, Medium](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/244?tab=files&show_file=1177). Choose the FFX archive. |
| Japanese 4K FMVs | OG Aspect Ratio FMV Restoration Project, [part 1](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/343?tab=files&show_file=1437), [part 2](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/343?tab=files&show_file=1438), and [part 3](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/343?tab=files&show_file=1439) |
| PS2-style faces | Restore PS2 but Fully Refined for [Tidus](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/227?tab=files), [Yuna](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/228?tab=files), [Wakka](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/229?tab=files), [Rikku](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/230?tab=files), [Seymour](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/231?tab=files), [Auron](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/232?tab=files), and [Lulu](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/233?tab=files) |
| HD character icons and PlayStation prompts | [HD Character Icons Catachrism](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/60?tab=files&show_file=922) and [Gamepad Icons for External File Loader](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/278?tab=files&show_file=1248) |
| Japanese voices and English text | [Japanese-audio patcher](tools/japanese_audio.py), using the Japanese audio already included in the Steam release |
| High FPS, menu timing fixes, and turbo | [Our FFX-60fps fork](https://github.com/jshethbright/FFX-60fps) |
| Texture read-ahead, shader reuse, black startup, and battle sound guard | [FFXOptimizations](https://github.com/jshethbright/FFXOptimizations) |
| Dialogue timing and procedural lip sync | [FFXLipSync](https://github.com/jshethbright/FFXLipSync) |
| Smoother frame pacing | [DXVK](https://github.com/doitsujin/dxvk/releases), 32-bit files from the release archive |
| Optional HDR | [ReShade with full add-on support](https://reshade.me/) and the [Final Fantasy X RenoDX add-on](https://github.com/clshortfuse/renodx/releases/download/nightly-20261126/renodx-ffx.addon32) |

## 1. Prepare the game

On a fresh install, use the Steam launcher to set the game to **English** and select your display settings. Start FFX once to create its settings and then exit. In Steam, open **Manage → Browse local files**. The directory with `FFX.exe` is called the game folder below.

Keep a backup of your saves and any files you replace. This setup uses External File Loader directly. If upgrading from UnX or Special K, remove their loader files according to their uninstall instructions before installing the new loaders.

## 2. Install External File Loader and the assets

Extract the External File Loader archive into the game folder. `dinput8.dll`, `simpleLog.dll`, and `hook.ini` go beside `FFX.exe`. `ff10-file-loader.dll` goes into `modules`, and its INI goes into `modules/config`.

Extract each pack's `ffx_data` folder into the root listed below. Merge all three movie parts into the same root. Use one high-poly model and one **LPv2** low-poly model per character where available. For the PS2-style look, choose the **PS2 hair** variant where the pack offers both styles. For the controller pack, choose one PlayStation prompt set and use its FFX files.

| Folder inside the game | Assets |
| --- | --- |
| `data/mods-restore-ps2-refined/ffx_data` | Character models and their matching face and hair textures |
| `data/mods-priority/ffx_data` | HD character icons and PlayStation prompts |
| `data/mods-japanese-4k-fmvs/ffx_data` | Japanese 4K FMVs |
| `data/mods-remastered-ffx/ffx_data` | FFX Re-Remastered base texture pack |

Replace the `[Paths]` section of `modules/config/ff10-file-loader.ini` with the following. Entries higher in the list win when packs provide the same file. Keep `allowNoVBF=false` and leave the original Steam archives in place.

```ini
[Paths]
faces=data/mods-restore-ps2-refined
ui=data/mods-priority
movies=data/mods-japanese-4k-fmvs
textures=data/mods-remastered-ffx
```

To remove the texture pack's branded splash, move the eight `0_?_512_448_0.dds.phyre` files from `data/mods-remastered-ffx/ffx_data/gamedata/ps3data/map/titl/titl02/2d/tex/d3d11` outside the configured mod roots. The game then uses its original graphics for that screen. [Texture pack splash discussion](https://www.nexusmods.com/finalfantasyxx2hdremaster/mods/244?tab=posts#:~:text=that%20specific%20screen)

## 3. Enable Japanese audio

Install [Python 3](https://www.python.org/downloads/windows/). With FFX closed, run this from the FFXPerfected repo and replace the example path with yours.

```powershell
python tools/japanese_audio.py "C:\path\to\your\FFX.exe" --apply
```

The script checks the original executable's hash, creates `FFX.exe.english-backup`, and redirects the audio and movie paths to the Japanese assets. Keep the game language set to **English** for menus and subtitles. To revert, restore the backup as `FFX.exe` while the game is closed. Steam file verification can also restore the original executable.

## 4. Install the FPS, optimization, and lip-sync mods

These repos provide source builds. Install [Visual Studio C++ Build Tools](https://visualstudio.microsoft.com/downloads/#build-tools-for-visual-studio) with the **Desktop development with C++** workload, x86 tools, and Windows SDK.

1. **FFX-60fps fork**. Clone the fork and build `loader.vcxproj` and `fps60.vcxproj` as **Release / Win32** from a Visual Studio Developer shell. With VS 2022, use `/p:PlatformToolset=v143` for both projects. Copy `artifacts/loader/Release/dbghelp.dll`, `artifacts/Release/fps60_ffx.dll`, and `ship/fps60.ini` beside `FFX.exe`. Use the fork's build and configuration instructions for details.
2. **FFXOptimizations**. Run `build.cmd` and copy `build/FFXTexturePrefetch.dll`, `build/FFXShaderReuse.dll`, and `build/FFXRuntimeFixes.dll` into `modules`. FFXShaderReuse skips the duplicate shader compiles that FFX issues as models load. FFXRuntimeFixes supplies the black startup background and battle sound guard.
3. **FFXLipSync**. Run `build.cmd` and copy `build/FFXProceduralMouth.dll`, `build/FFXVoiceTiming.dll`, and optionally `build/FFXFMODMixer.dll` into `modules`. If you hear audio dropouts, move the mixer DLL out of `modules` to restore the original FMOD buffer size.

Set `logging=0` under `[fps60]` in `fps60.ini` for quiet play. Add `[Diagnostics]` with `Logging=0` to `modules/config/FFXTexturePrefetch.ini`, `modules/config/FFXShaderReuse.ini`, and `modules/config/FFXLipSync.ini` to quiet those modules. The GPU texture trace add-on is for profiling sessions.

## 5. Set up HDR and the controller

For **HDR**, enable HDR in Windows, then install the full add-on build of ReShade for `FFX.exe` using **DirectX 10/11/12**. Put `renodx-ffx.addon32` beside `FFX.exe`. Open the ReShade overlay to set RenoDX peak brightness and game paper white for your display. ReShade serves as the RenoDX host here. Skip the shader preset packs. The SDR paper-white FMV mode tested locally is a custom RenoDX option and may be absent in the upstream build.

**DXVK** removes the hitches on character swaps and model loads at high frame rates. AMD's D3D11 driver stalls when FFX repeatedly rewrites its large vertex buffer, and DXVK handles those rewrites without waiting. It also compiles shaders in the background on GPUs that support graphics pipeline libraries. To keep RenoDX working, ReShade stays on D3D11 and loads DXVK beneath it as a proxy library.

1. Rename ReShade's `d3d11.dll` in the game folder to `dxgi.dll`. If you installed ReShade as `dxgi.dll`, keep that name.
2. From the DXVK archive's `x32` folder, copy `d3d11.dll` beside `FFX.exe`, and copy `dxgi.dll` there as `dxgi_dxvk.dll`.
3. Append the following to `ReShade.ini`.

   ```ini
   [PROXY]
   EnableProxyLibrary=1
   ProxyLibrary=dxgi_dxvk.dll
   ```

4. Create `dxvk.conf` beside `FFX.exe`.

   ```
   dxgi.deferSurfaceCreation = True
   d3d9.deferSurfaceCreation = True
   ```

`FFX_d3d11.log` should list your GPU and `Graphics pipeline libraries supported`. `ReShade.log` should show RenoDX hooking a device with `api: d3d11`. The first sessions may stutter briefly as DXVK fills its shader cache. Tested with DXVK 3.2 and ReShade 6.8.0. To undo, delete `d3d11.dll`, `dxgi_dxvk.dll`, and `dxvk.conf`, rename `dxgi.dll` back to `d3d11.dll`, and remove the `[PROXY]` section.

For a **DualSense or DualSense Edge**, enable Steam Input for the game and start with the controller's **Default** hardware profile. In Steam's controller layout, bind a rear paddle to a regular keyboard **F9** command. Set the following under the existing `[rows]` section of `fps60.ini`.

```ini
DEV-TURBO=1
DEV-TURBO-KEY=120
DEV-TURBO-SPEED=10
```

Hold the paddle to fast-forward and release it to resume normal speed. `120` is the Windows key code for F9, so this binding works with Num Lock off. The prompt texture changes the displayed glyphs. Use your Steam Input layout to change which physical button the game receives.

## 6. Launch and check

Launch **Final Fantasy X** through Steam. Check for English menus and Japanese dialogue, restored faces, and the expected controller prompts. In the game's **Config** menu, start at **60 FPS**, then try **120 FPS** if your display and PC can hold it. If Windows is using a lower refresh rate, adjust it in Windows or check the in-game V-Sync setting. Test a battle and a voiced scene before changing more settings.

If something fails, verify the game build and loader first. Enable the relevant logs temporarily, then add the title-specific module or texture pack back one at a time. The optional direct launcher and cursor tweaks used locally are independent of this setup.
