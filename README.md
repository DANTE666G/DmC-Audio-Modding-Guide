# How to create an audio replacement mod for DmC: Devil May Cry?

DmC: Devil May Cry’s audio files are packed in `.apk` format. The audio packaging structure can be described as “a container within a container.” The files must be unpacked before individual audio files can be accessed and modified.

```
.apk files (AudioPackage: audio resource package)
└── Multiple .bnk files (Wwise SoundBank: Wwise audio banks)
    └── Multiple .wem files (Wwise Encoded Media: encoded audio streams)
```

Therefore, the process of creating an audio replacement mod is: **Unpack the audio → Modify the target audio files → Repack the audio**

The tools required for this project are located in the datas folder.

## Project Directory Structure:

```bash
DmC_Audio_Modding/
├── datas/
│   ├── output/				# Stores the .bnk, .wem and other files generated during the process.
│   ├── pics/				# Detailed images used in README.md.
│   └── tools/				# Required tools.
└──  models/
    ├── quickbms_win/		# General-purpose audio conversion tool.
    ├── Scripts/			# Audio package processing scripts.
    └── Wwiser_Python/		# Audio event tree preview tool.
```

## How to locate the original files?

**Quick method: Search for `apk` in the game’s root directory.**

Dante’s main campaign audio packages are located in `\DevilGame\CookedPCConsole` and use the `Main_PC` prefix.

Vergil DLC audio packages are located in `\DevilGame\Published\Content\DLCVergilsDownfall` and use the `DLC1_PC` prefix.

Files without a language suffix, such as `Main_PC.apk` and `DLC1_PC.apk`, contain general sound effects.

The suffixes of the remaining files indicate the language of the dialogue.

For example, the English audio package is `Main_PC_INT.apk` `DLC1_PC_INT.apk`, while the German audio package is `Main_PC_DEU.apk` `DLC1_PC_DEU.apk`.

Note that all character generic battle cries from all language versions are also included in `Main_PC.apk`.

**PLease always back up the original audio package files before making any changes to avoid unnecessary problems.**

## How to unpack the audio packages?

This project already includes the [QuickBMS](https://github.com/LittleBigBug/QuickBMS/releases) tool.

This step requires the `.bms` script included with this project. The script was created by AlphaTwentyThree.

<sub>Note: No records were kept while working through this step, so a reference source cannot currently be provided. Apologies for the inconvenience.</sub>

Open a Command Prompt in the root directory `DmC_Audio_Modding`, and use the script to extract the `.bnk` and then `.wem` files.

**Replace `!!!!file_name.apk here!!!!` in the command with the name of the audio package file, then run the following commands in order.**

**Make sure to preserve the spaces between the commands. Do not remove them.**


```bash
models\quickbms_win\quickbms.exe models\Scripts\DmC_apk_to_bnk.bms datas\!!!!file_name.apk here!!!! datas\output\Extracted_BNK
```

```bash
models\quickbms_win\quickbms.exe models\Scripts\DmC_bnk_to_wem.bms datas\output\Extracted_BNK datas\output\Extracted_WEM
```

The extracted `.bnk` files are named using their hexadecimal IDs: `hexadecimal_ID.bnk`.

The resulting `.wem` files are named using the format: `.wem_DIDX_media_ID_(source_bnk_filename).wem`.

### [Optional Step 1] View the event tree in a `.bnk` file

This project includes the [Wwiser](https://github.com/bnnm/wwiser) tool.

**Please download Python yourself.**

Open a Command Prompt in the `DmC_Audio_Modding` root directory and use the following command to launch the interface:

<sub>(If Python is added to your system PATH, you can simply double-click the file to open it.)</sub>

```bash
python models\Wwiser_Python\wwiser.pyz
```

Once the Wwiser window appears, click `Load Dirs` and select the `output` folder. The program will load all `.bnk` files in the folder.

Once the log stops scrolling, click `View Banks` to view the event tree structure.

Press `Ctrl+S` to save the page for later reference.

Saving it as `.mhtml` is recommended for easy sharing, while `.html` is more convenient for local viewing only.

In the event tree, the `hexadecimal ID` in the `.bnk` filename corresponds to the `bank_names` field,

while the `.wem_DIDX_media_ID` in the `.wem` filename corresponds to the `media_id` field.

### [Optional Step 2] Rename .wem files to their corresponding event names

**Step 2 requires Step 1 to be completed first.**

In the Wwiser window, click `Dump Banks` to save the audio structure as a `.txt` file in the `output` folder.

Locate the `rename_wem_A.py` script included with this project.

It is located at `...\DmC_Audio_Modding\models\Scripts`. The script was created by the project author.

**Copy the command below and run the renaming script using Command Prompt:**

```bash
cd /d !!!!Your actual file path!!!!\DmC_audio-master\DmC_Audio_Modding\datas\output
```

```
python !!!!Your actual file path!!!!\models\Scripts\rename_wem_A.py banks.txt Extracted_WEM
```

After the process is complete, event-name prefixes will be added to the original filenames.

TThe final filename format will be: `bank-name_event-name_wem-hex-ID.wem` (or `bank-name_event-name_wem-hex-ID_wem-dec-ID.wem` in case of naming conflicts).

**If `rename_wem_A.py` does not work, use the alternative `rename_wem_B.py` instead.**

<sub>During the preparation of this project documentation, the author (of this English tutorial who also discovered the methods documented in the first half of the tutorial) rewrote Script B as Script A. The rewritten script has not yet been tested or verified. We apologize for any inconvenience this may cause.</sub>

There is a difference in the output when the same WEM ID is referenced by multiple Banks. The second script will use the result from the last Bank it reads.

Example with Script B, suppose the following structure exists:

```text
Bank: Bank_Hero
10001  VO_Attack

Bank: Bank_NPC
10001  VO_Greeting
```

The renamed file will be `VO_Greeting_a1b2c3d4.wem`. This causes the information from `Bank_Hero` to be lost, making it impossible to determine which Bank the file originally belonged to.

Script A improves upon this by automatically adding the corresponding Bank name to the beginning of the filename when a file matches a rule that includes Bank information.

For example:`Bank_Hero_VO_Attack_a1b2c3d4.wem`and`Bank_NPC_VO_Greeting_a1b2c3d4.wem`

## Prerequisites for Audio Replacement

### Check the Original .wem File

**This project includes the compatible installer and plugin files in `...\DmC_Audio_Modding\datas\tools`.**

Audio viewer and required plugins:

Viewer: [foobar2000](https://www.foobar2000.org/)

Plugin: [vgmstream](https://vgmstream.org/)

**Install the plugin:**

- Open `foobar2000` and select **Library →Configure → Components**

  ![image-20260621112442575](datas/pics/image-20260621112442575.png)

- Click `Install`, select the downloaded vgmstream file, click `Apply`, and confirm the restart when prompted.

  ![image-20260621112531920](datas/pics/image-20260621112531920.png)

**Open the files:**

- Drag and drop files or folders directly into the window.
- Or use File → Add Folder to open a folder.

Once you have found the audio file you want to modify, right-click it and select `Properties → Details`. Under the `General` section, check the `Duration`, `Sample Rate`, `Bitrate`, and `Channels` fields.

**Replace the corresponding ID in the `!!!!xxx ID!!!!` placeholders, then use the following command to check the trigger chain:**

```bash
python models\Scripts\trace_wem_event.py datas\output\banks.txt !!!!Decimal ID!!!! --bank !!!!Hexadecimal ID!!!!
```

The author of this step attempted to replace Dante’s voice line from Osiris Shredder.

This voice line uses a mono WEM (`99247340`) layered with a multichannel WEM (`361484552`) for playback, and is triggered randomly with a certain probability during gameplay.


The parsed trigger chain:

```
Event 1819967080
└── Action 756004009 [Play]
    └── Switch 910033169
        └── State 361516992
            └── Random/Shuffle 456884204 (1 of 6)
                └── Layer 966537895
                    ├── WEM 361484552
                    └── WEM 99247340
```

### Generate the Replacement `.wem` File

**This project include required tools for the corresponding version. The installer is located in `...\DmC_Audio_Modding\datas\tools.`**

Audio processing tool used in this step:

[Audiokinetic](https://www.audiokinetic.com/en/download)

The author of this step used the 2016 version. In the sidebar, select the **legacy** version of Wwise.

After installation, click `Create New Project` (the last option).

![image-20260621102547577](datas/pics/image-20260621102547577.png)

Click `Project → Import Audio Files`, select the prepared `.wav` file, and click `Import`.

> If you need to convert audio files from other formats to `.wav`, you can use foobar2000. Select the file, right-click it, choose `Convert → Quick Convert`, select `WAV`, then click `Convert` and save the output file.

After closing the window, go to `Actor-Mixer Hierarchy → Default Work Unit` in the left navigation panel. You should see the audio file you just imported there.

An asterisk `*` will appear in the upper-right corner of the directory name.

![image-20260621102444365](datas/pics/image-20260621102444365.png)

If a project is already open, you can simply drag and drop the audio file into this directory.

Select the audio file, then find `Source Settings` in the navigation bar at the top of the center panel and click `Edit`.

![image-20260621102744726](datas/pics/image-20260621102744726.png)

Set the `Sample Rate`, select `Vorbis` as the `Format`, and leave `Quality` at the default value of `4` (64 kbps). Click `Convert` to start the conversion.
If a dialog box briefly appears and disappears, the conversion is complete.

![image-20260621102959338](datas/pics/image-20260621102959338.png)

By default, the project is saved in the `Documents` folder on the C: drive. The generated files are located in the project cache directory:
`WwiseProjects\ProjectName\.cache\Windows\SFX`

The name of the final folder may be different, but there should normally be only one folder at this level.

You can locate the newly generated `.wem` file by checking its filename and modification date.

If the converted `.wem` file is larger than the original, you can lower the `Quality` setting. Neither of the two authors has tested methods for increasing the size of `.wem` or `.bnk` files.

The older version of Wwise provides only limited basic audio editing capabilities.

If you do not want to install additional software and only need to perform basic audio processing, you can use an online audio tool in your browser.

- Basic audio processing: [Audio editor](https://tools.aihezi.chat/zh/tools/audio-editor/)
- Basic audio processing: [SoniqTools](https://soniqtools.com/zh/mono-stereo)

> Incompatible approach: Using the latest version of Wwise
>
> Problem: Newer versions of Wwise generate additional RIFF chunks, making the resulting files incompatible with DmC's older decoder and therefore unusable.

## Replace the Audio

### Replace Audio Within a `.bnk` File

Run the `.bnk` modification script.

Fill in the corresponding values, and make sure to preserve the spaces between each field.

> If the audio you want to replace consists of only one mono or multichannel file, you only need to run the command once.

```bash
python models\Scripts\replace_wem_in_bnk.py [BNK file to modify] [Replacement WEM file] [Corresponding WEM ID] [Output file]

```

Example command used by the author when testing this step:

```
python models\Scripts\replace_wem_in_bnk.py datas\output\Extracted_BNK\5809be10.bnk datas\1.wem 99247340 datas\output\Modified_BNK\5809be10.bnk
python models\Scripts\replace_wem_in_bnk.py datas\output\Modified_BNK\5809be10.bnk datas\2.wem 361484552 datas\output\Modified_BNK\5809be10.bnk
```

Simulated replacement command (does not perform the actual operation):
```bash
python models\Scripts\replace_wem_in_bnk.py datas\output\Extracted_BNK\[BNK file to modify] datas\[Replacement WEM file] [Corresponding WEM ID] datas\output\[Output file] --dry-run
```

### Pack into an `.apk` File

Run the script to modify and inject the `.apk` file.

Replace the corresponding fields as prompted.

```bash
models\quickbms_win\quickbms.exe -w -r models\Scripts\DmC_apk_to_bnk.bms [APK file to be overwritten] [Folder containing the BNK files generated in the previous step (a separate folder is recommended)]

```

Example command used by the author when testing this step:

```
models\quickbms_win\quickbms.exe -w -r models\Scripts\DmC_apk_to_bnk.bms datas\Main_PC.apk datas\output\Modified_BNK
```

If the new `.bnk` file is larger than the original, use `Reimport2` (untested) as follows:

```
models\quickbms_win\quickbms.exe -w -r -r models\Scripts\DmC_apk_to_bnk.bms datas\Main_PC.apk datas\output\Modified_BNK
```

Replace the original `.apk` file in the game directory with the modified one to apply the mod.

**Be sure to back up the original file to avoid unnecessary problems.**


> Record of unsuccessful methods:
>
> 1. Use[wwiseutil](https://github.com/hpxro7/wwiseutil/releases)
>
> Open the .bnk file.
>
> Note: WEM headers inside a .bnk file are indexed starting from 0 by default, while the files displayed when opening the archive are indexed starting from 1. Add 1 to the corresponding index.
>
> Problem: The modified .bnk file cannot be opened with Wwiser. The original file may contain additional information that is lost during the modification process.
>
> 2. Use[BNKEditor](https://github.com/marieismywaifu/BNKEditor/releases/tag/v1.0) (Requires a Java environment to run)
>
> The process is the same as with WwiseUtil, but it does not use numbered entries, making it more difficult to locate the file. You can refer to the approximate location in WwiseUtil for guidance.
>
> Problem: The modified `.bnk` file can be opened with Wwiser, but after the modified audio is triggered once in-game, subsequent files fail to load. This is because the original file uses 16-byte alignment, while the modified file breaks the required alignment.


> Other issues encountered (resolved):
>
> 1. Bank becomes invalid after being played once: The file size changes, causing subsequent reads to fail.
>
> Solution: Modify the sizes stored in both the `DIDX` and `HIRC` sections.
>
> 2. All audio stops working after one playback: This is related to Wwise Vorbis’s private channel layout field, which the author does not fully understand.
>
> Solution: The replacement process now automatically checks and modifies this field. The changes can be viewed in the console output.


## References

This project is a translation of [the Chinese documentation written by my friend](https://github.com/Attachedwindow/DmC_audio), along with some content corrections and revisions.

The goal is to standardize the terminology and make the steps clearer and easier to follow, unnecessary files have also been removed.

[DmC Devil May Cry 2013 - Sound Files](https://www.gildor.org/smf/index.php?PHPSESSID=0779f2da93439f72ecad24d97c79e099&topic=1733.15)

[【新鬼泣】DmC鬼泣音频仅提取教程](https://www.bilibili.com/video/BV195FEzREwh/)

[【DmC鬼泣】音频结构拆解和mod思路（看简介）](https://www.bilibili.com/video/BV1B6jB67EVL/)

[MyBlog/如何快速通过Foobar2000＋vgmstream解包转换游戏音效？](https://github.com/Leoheren/MyBlog/blob/main/如何快速通过Foobar2000＋vgmstream解包转换游戏音效？.md)

[【Wwise Launcher】wav转wem(opus编码)教程-百度贴吧](https://tieba.baidu.com/p/6926439653)

[HELP\] — .BNK audio file is muted in game after repackaging. Thread - IndieDB](https://www.indiedb.com/forum/thread/help-bnk-audio-file-is-muted-in-game-after-repackaging)
