# Credits

This tool was taught and tested only on pictures and expert marks that other people made and shared. They were not involved in this project.

**Taught on**
- Tang Z, Chuang KV, DeCarli C, Jin LW, Beckett L, Keiser MJ, Dugger BN. *Interpretable classification of Alzheimer's disease pathologies with a convolutional neural network pipeline.* Nature Communications 2019;10:2173. [doi:10.1038/s41467-019-10212-1](https://doi.org/10.1038/s41467-019-10212-1). Data: [Zenodo 1470797](https://doi.org/10.5281/zenodo.1470797), CC BY 4.0.
- Wong DR, Magaki SD, Vinters HV, Yong WH, Monuki ES, Williams CK, Martini AC, DeCarli C, Khacherian C, Graff JP, Dugger BN, Keiser MJ. *Learning fast and fine-grained detection of amyloid neuropathologies from coarse-grained expert labels.* Communications Biology 2023;6:668. [doi:10.1038/s42003-023-05031-6](https://doi.org/10.1038/s42003-023-05031-6). The 200 test pictures and marks: [keiserlab/amyloid-yolo-paper](https://github.com/keiserlab/amyloid-yolo-paper), MIT, Copyright (c) 2021 keiserlab.

**Final exam**
- Wong DR, Tang Z, Mew NC, Das S, Athey J, McAleese KE, Kofler JK, Flanagan ME, Borys E, White CL 3rd, Butte AJ, Dugger BN, Keiser MJ. *Deep learning from multiple experts improves identification of amyloid neuropathologies.* Acta Neuropathologica Communications 2022;10:66. [doi:10.1186/s40478-022-01365-0](https://doi.org/10.1186/s40478-022-01365-0). Marks: [keiserlab/consensus-learning-paper](https://github.com/keiserlab/consensus-learning-paper). Pictures: [osf.io/xh2jd](https://osf.io/xh2jd/) (under Files, choose Google Drive). None of these pictures are copied here.

**Example pictures in `examples/`**
- The six small ones are from Tang 2019, CC BY 4.0, unchanged apart from their file names. `docs/examples.jpg` is changed: the six were enlarged, joined and labelled. Licence: <https://creativecommons.org/licenses/by/4.0/>.
- `bigger-picture.jpg` is from Wong 2023, MIT, unchanged apart from its file name. The licence text is in [LICENSES/amyloid-yolo-paper-MIT.txt](LICENSES/amyloid-yolo-paper-MIT.txt).

**Pictures on the webpage (`site/img/`)**
- `ex1` to `ex6` are the same six from Tang 2019, CC BY 4.0. The five in the viewer, their small copies and `og.jpg` are from Wong 2023, MIT, resized; `og.jpg` is also recoloured, cropped and labelled. `step1`, `step2` and `step4` are cut from one of the same pictures (Wong 2023, MIT); the last two are recoloured.

**Software:** PyTorch and torchvision (ResNet-18 and ConvNeXt-Tiny, started from torchvision's ImageNet weights), OpenCV, NumPy, safetensors.
