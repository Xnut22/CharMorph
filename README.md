# CharMorph

CharMorph is a character creation tool for Blender.
It uses base meshes and morphs from ManuelbastioniLAB/MB-Lab while being designed for easy creation of new models and modification of existing ones.

This addon reimplements most of MB-Lab's features, but it currently does not contain any MB-Lab code.
It uses a different database format and other internal differences, as well as less hard coded features.   

It is planned that CharMorph won't be limited to humanoids. Animals and other creatures are welcome at CharMorph too.

## Options:

* **Shape keys:** Morph and expression shape keys are imported by default,
  preserving the character sliders and allowing editing in Blender. This can
  use substantially more memory; disable the shape-key options before import
  to use external morph data instead.

* **Use local materials:**

  Make a copy of local materials instead of importing them every time.

  It is safe to use this if you're creating a scene from scratch, but it is recommended to disable this option if you already have MB-Lab/older Charmorph characters in your scene.

## Differences from MB-Lab:

* Noticeably improved performance
* Direct setting of skin and eyes color
* Material displacement instead of displacement modifier.
  This means there will be no real displacement in EEVEE, but a nice live preview with bumps is available.  
  In Cycles, the skin material is set to "Displacement and bump" by default.
* Hairstyles
* Realtime asset fitting with combined masks
* Rigify support with full face rig
* Alternative topology feature for applying morphs to models with different topology
* Characters are created at the 3D cursor's location, not always at world origin

## Downsides

* Rig is added only at finalization, because it takes quite a long time for Rigify to generate a rig and I have no idea if it's possible to morph such rig in real time.
* Still lacking some features (Automodelling, measures) just because I don't use them in my projects. Maybe they'll be implemented later.

## Development notes

This project uses git submodules, so you need to use `git clone --recursive` when cloning this repository. If you forgot to do so, you can execute the following commands individually after cloning:
```
cd CharMorph
git submodule init
git submodule update
cd data
git submodule init
git submodule update
``` 

## Installation manual

* Download `dist/CharMorph-Blender-5.3.zip` from this repository. This package
  contains the add-on only, not the character library.
* If updating an existing installation, back up its `CharMorph/data` folder
  before replacing the add-on. In Blender 5.3, use **Edit > Preferences > Get
  Extensions > Install from Disk**, and select the ZIP.
* Restore the library into the installed add-on's `CharMorph/data` folder. For
  a new installation, obtain the
  [CharMorph database](https://github.com/Upliner/CharMorph-db) including its
  nested submodules (for example with `git clone --recursive`) and place its
  contents in that folder. Restart Blender after adding the data.

The sample `examples/Antonia-test.blend` was created with CharMorph. Its
Antonia Polygon character and morphs are by Olaf Delgado-Friedrichs and
contributors, under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/);
see `examples/Antonia-license.txt`.

## Links

* Features showcase on this [BlenderArtists forum thread](https://blenderartists.org/t/charmorph-character-creation-tool-mb-lab-based/1252543)
* Discord server: https://discord.gg/bMsvxN3jPY
