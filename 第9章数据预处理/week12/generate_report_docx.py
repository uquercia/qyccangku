from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

WEEK12_DIR = Path(__file__).resolve().parent
CHAPTER_DIR = WEEK12_DIR.parent
FIG_DIR = CHAPTER_DIR / "figures"
OUTPUT_DOCX = WEEK12_DIR / "项目报告.docx"


def set_font(run, font_name="微软雅黑", size_pt=10.5, bold=False, color_rgb=(0, 0, 0)):
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.font.color.rgb = RGBColor(*color_rgb)
    rPr = run._r.get_or_add_rPr()
    rPr.get_or_add_rFonts().set(docx.oxml.ns.qn("w:eastAsia"), font_name)


def add_styled_paragraph(doc, text="", style="Normal", space_before=0, space_after=6, line_spacing=1.15, align=WD_ALIGN_PARAGRAPH.LEFT):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    p.alignment = align
    if text:
        run = p.add_run(text)
        set_font(run)
    return p


def main():
    doc = docx.Document()

    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1.25)
        section.right_margin = Inches(1.25)

    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_before = Pt(12)
    title_p.paragraph_format.space_after = Pt(18)
    run = title_p.add_run("第9章 CelebA 人脸属性数据集：数据获取、预处理\n与探索性数据分析（Week12 项目报告）")
    set_font(run, "微软雅黑", 18, bold=True, color_rgb=(0, 0, 0))

    def add_heading_1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        set_font(run, "微软雅黑", 14, bold=True, color_rgb=(0, 0, 0))
        return p

    def add_heading_2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        set_font(run, "微软雅黑", 12, bold=True, color_rgb=(0, 0, 0))
        return p

    def add_body(text, bold_prefix="", indent=True):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.25
        if indent:
            p.paragraph_format.first_line_indent = Pt(21)
        if bold_prefix:
            run_prefix = p.add_run(bold_prefix)
            set_font(run_prefix, "宋体", 10.5, bold=True)
        run_text = p.add_run(text)
        set_font(run_text, "宋体", 10.5)
        return p

    def add_figure(img_filename, caption):
        img_path = FIG_DIR / img_filename
        if img_path.exists():
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(8)
            p_img.paragraph_format.space_after = Pt(4)
            p_img.paragraph_format.keep_with_next = True
            p_img.add_run().add_picture(str(img_path), width=Inches(5.5))

            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_before = Pt(0)
            p_cap.paragraph_format.space_after = Pt(12)
            run_cap = p_cap.add_run(caption)
            set_font(run_cap, "楷体", 9, color_rgb=(100, 100, 100))
        else:
            p_err = doc.add_paragraph()
            p_err.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run_err = p_err.add_run(f"[未找到图片: {img_filename}]")
            set_font(run_err, "微软雅黑", 9, color_rgb=(200, 0, 0))

    add_heading_1("一、 项目背景与数据获取")
    add_heading_2("1.1 项目背景")
    add_body(
        "在当今计算机视觉与人脸识别技术蓬勃发展的背景下，对高质量、大规模人脸标注数据的深度处理和分析显得尤为关键。"
        "本阶段任务是针对国际计算机视觉界最经典的基准人脸属性数据集 CelebA (Large-scale CelebFaces Attributes Dataset) "
        "进行端到端的数据获取、高标准深度清洗、自适应缺失值防御、多维异常值诊断与裁剪、精细化特征工程与特征筛选，"
        "并结合统计学原理进行深度的探索性数据分析（EDA），从而为 Week13 的多类型分类建模和人脸微笑预测提供极具鲁棒性的特征输入。"
        "由于先前使用的数据集存在部分字段不完整、无法完整覆盖学术基准的问题，本次重做决定接入完整的 CelebA 数据。考虑到本次拿到的原始数据集"
        "包含高达 20GB+ 的超大型图像压缩包（如 img_a.7z、img_celeba.7z 等），全量解压不仅消耗超过 40GB 的本地磁盘空间，还会因大量碎片小文件"
        "导致机械硬盘或固态硬盘读写性能骤降。为此，我们根据现代数据科学中“特征提取与图像解码分离”的轻量化架构，制定了“标注表全量关联挖掘、"
        "图像包按需延迟解压”的高效处理流水线。这不仅保证了 202,599 条样本在结构化维度的完整关联，也避免了无谓的磁盘开销，大幅提升了数据流转速度。"
    )

    add_heading_2("1.2 数据导入与多表解析")
    add_body(
        "CelebA 数据集作为学术界广泛使用的高标准人脸属性基准，其标注数据设计精细、规模庞大，共包含 202,599 条高维人脸属性与空间几何记录。"
        "数据导入阶段，我们通过 Python 的 pathlib 库，设计了自动化多路径探测适配器，能够自动在本地 C 盘、D 盘和外置 G 盘存储介质中自适应"
        "定位数据集主目录。在读取这四张具有不同文本特征、包含复杂控制行和元数据的 TXT 标注文件时，我们设计了专用的多模态文本解析算法："
    )
    add_body(
        "第一行为总样本数（声明为 202599），第二行为 40 个二值人脸属性名（如 Smiling、Male、Eyeglasses、Attractive 等），第三行起为数据行。"
        "由于属性名行不包含首列 image_id，导致该行的列数比实际数据行少一列，若直接使用普通的 pandas.read_csv 自动解析表头，"
        "会导致严重的数据错位和索引解析异常。为了优雅解决该技术细节，我们采用了“先流式读取前两行提取元信息与属性名列表，"
        "然后使用 pandas 加载第三行以下的数据体，并在读入时显式跳过前两行（skiprows=2）、使用 sep=r'\\s+' 正则表达式适配不定宽空格，"
        "最后手动绑定完整的 41 列自定义列名”的超稳健方案，确保了属性矩阵的高精度读入，并将数据类型指定为占用内存极小的 int8 类型。",
        bold_prefix="1. 属性表 (list_attr_celeba.txt)："
    )
    add_body(
        "该文件结构相对扁平，每行记录了一张图片名以及对应的人物身份唯一 ID 编号。整个数据集共涵盖 10,177 个不同的明星身份。"
        "我们通过 sep=r'\\s+' 读取，并将 identity_id 显式转化为 int32 类型，以便于后续在百量级图像分类中进行高效的分组统计与索引。",
        bold_prefix="2. 身份表 (identity_CelebA.txt)："
    )
    add_body(
        "该文件记录了人脸在原始未裁剪图像中的具体坐标与尺寸。第一行为总行数，第二行为字段声明，从第三行起为 image_id 加上人脸框左上角坐标 x1, y1 "
        "以及边界框的宽度 width 和高度 height。我们针对此表设计了列名跳过读取逻辑，并将四维空间特征统一转为 32 位有符号整型数进行后续计算。",
        bold_prefix="3. 边界框表 (list_bbox_celeba.txt)："
    )
    add_body(
        "包含人脸最关键的 5 个面部几何特征点（左眼、右眼、鼻尖、左嘴角、右嘴角）在对齐图像中的具体二维 x、y 坐标，共 10 列坐标数值。"
        "本方案中，我们选择使用对齐（Align）版本的关键点标注表，而不是原始未对齐版本。这是因为对齐版本的人脸已经在图像中心进行了旋转和缩放归一化，"
        "使得关键点坐标具有极强的空间可比性，消除了由于拍摄距离、相机姿态带来的尺度差异，非常利于我们后续基于面部欧式距离进行几何特征工程。",
        bold_prefix="4. 对齐关键点表 (list_landmarks_align_celeba.txt)："
    )

    add_heading_1("二、 数据清洗与对齐校验")
    add_heading_2("2.1 重复值检测与格式规范化")
    add_body(
        "为了保证数据分析的准确性，防止重复观测值干扰分类模型的泛化边界，我们对读入的 4 张原始数据表分别设计了两轮高标准的重复值审查机制。"
        "第一轮为完全重复行检测（drop_duplicates），即检测是否有完全相同的脏数据行；第二轮为核心关联键 image_id 维度的去重校验，"
        "防止单张图片存在多条冲突的属性标注。审查结果显示：在处理 202,599 条庞大观测记录时，四张表的重复样本数、冲突样本数均严格为 0。"
        "这得益于 CelebA 数据集极其严格的官方人工审核与质控。在数据格式规范化方面，为了防止不同操作系统或不同文本编辑器在行尾产生的隐形空格"
        "或换行符破坏后续的多表合并（Merge）操作，我们利用 pandas 的 string 矢量化引擎对四张表的 image_id 统一执行了 .str.strip() 空间去空，"
        "并将所有列的空格清除干净，从根本上排除了关联时的哈希键错位风险。"
    )
    add_heading_2("2.2 跨表关联一致性校验")
    add_body(
        "在执行最终的多表横向级联（Merge）之前，为了避免“悬挂元组”或者关联产生大量的 NaN 空值，我们对 4 张独立表的 image_id 集合执行了严格的"
        "对称差集（Symmetric Difference）校验。校验结果显示：identity 表、bbox 表以及 landmarks 表相比 attributes 属性基准表，"
        "其缺失样本数和冗余样本数均严格为 0。这一对齐校验（Alignment Validation）的完美通过，验证了多源异构标注文件在样本粒度达到了完美的"
        "100% 同步。在执行 pandas 的左连接合并后，合并宽表的数据规模在无任何信息丢失的情况下精准保持为 202,599 行，且没有产生任何人工拼接导致的脏数据。"
    )

    add_heading_1("三、 缺失值与异常值检测与深度处理")
    add_heading_2("3.1 缺失值深度防御机制")
    add_body(
        "虽然 CelebA 作为著名的顶级公开数据集，在全量 202,599 条原始记录中的缺失值扫描结果为 0，但遵循工业级数据流水线“防微杜渐、"
        "动态兼容”的设计原则，我们在数据预处理管道中部署了完善的类型自适应填充算法。该防御机制并非简单的硬编码，而是针对数据的不同物理含义"
        "进行了精细化的策略自适应设计："
    )
    add_body(
        "由于面部二值属性均为二值编码，使用常规的数学均值填充会产生连续型小数（例如 0.45），彻底破坏其分类属性。因此，我们设定在面临属性缺失时，"
        "采用该属性在全量样本中的众数（Mode）进行填充，以确保数值分布的物理一致性。",
        bold_prefix="- 属性二值特征（众数填充）："
    )
    add_body(
        "由于边界框坐标、人脸尺寸、关键点坐标均属于连续型的空间物理量，易受到拍摄角度、遮挡等极端偶发环境的干扰。使用算术均值容易被极少数极端大图"
        "拉偏（例如一张超高清海报的坐标值会严重影响成千上万张日常小图的均值）。因此，我们统一采用对异常噪点极具抗性的中位数（Median）作为填充算子，"
        "确保几何重构的稳健性。",
        bold_prefix="- 空间坐标与几何特征（中位数填充）："
    )
    add_body(
        "人物身份 ID 是一个离散且不可推导的分类主键，不具备任何合理的数学填充逻辑（无法用众数或中位数赋予其虚假明星身份）。因此，一旦发生身份主键缺失，"
        "程序将采取最稳妥的整行直接剔除（Drop）策略，防止在多分类或身份识别训练中引入严重的语义噪声。",
        bold_prefix="- 明星身份主键（整行剔除）："
    )

    add_heading_2("3.2 异常值检测与 IQR 稳健裁剪")
    add_body(
        "相比于完美的零缺失值状态，我们在数据分布诊断（Distribution Diagnostics）中发现了由于拍摄环境多元化和极少数人工标注失误"
        "所带来的异常值与超长尾分布，并实施了物理极值修复与统计极值截断相结合的深度治理方案："
    )
    add_body(
        "在人脸边界框的物理约束检查中，x1、y1 的最小值均大于等于 0 表现正常。但在检测 width 和 height 列时，我们成功捕捉到了 1 条宽度和高度"
        "小于等于 0 的记录。在图像空间几何学中，非正数的尺寸是物理不可能的，这显然属于原始数据标注中的罕见失误。程序通过 invalid_mask 迅速定位，"
        "并采用该列排除异常后的正样本中位数（width 中位数 164.0 像素，height 中位数 227.0 像素）进行了合规性强制平滑替换，消除了计算衍生特征时的潜在崩溃隐患。",
        bold_prefix="1. 边界框物理极值修复："
    )
    add_body(
        "通过 pandas 的 describe() 我们发现，人脸边界框尺寸的右偏现象极度严重。width 的均值仅 194，但极大值高达 3,827；height 的均值仅 268，"
        "但极大值高达 5,299。这客观上反映了 CelebA 原始图片来源广泛，既有超低清头像，也有单反拍摄的超大分辨率海报。在机器学习算法中，"
        "如此宽幅度的输入跨度容易导致距离计算失衡。为此，我们使用了 3 倍 IQR（四分位距）截断算法（Clipping），对超出合理置信区间的几何离群点进行了稳健的“物理拉回”：\n"
        "  - width 列将大于 524 像素的极端大值、小于 0 的极端小值剪切至 [0.0, 524.0] 区间内，共平滑校正了 6,223 条长尾记录；\n"
        "  - height 列将大于 726 像素的极端值、小于 0 的值剪切至 [0.0, 726.0] 区间内，共平滑校正了 6,182 条长尾记录；\n"
        "  - 同理，10 个关键点坐标也严格执行了 3 倍 IQR 的稳健裁剪，使得人脸关键点坐标彻底摆脱了极少数拍摄偏差或离群噪点对后续几何建模的污染。",
        bold_prefix="2. 基于 3 倍 IQR 的统计截断："
    )

    add_heading_1("四、 特征工程与标签泄漏防护")
    add_body(
        "特征工程是整个机器学习数据准备中最具创造力和业务指导意义的环节。利用人脸边界框的空间尺寸和对齐关键点的空间几何关联性，"
        "我们通过严密的物理重构，手工提取了 8 个极具面部生理学和几何拓扑意义的高价值衍生特征，这极大丰富了模型的感知空间："
    )
    add_heading_2("4.1 空间几何衍生特征")
    add_body("计算公式为 width * height。该连续型特征精确地量化了人脸在整张图像中所占据的感知像素面积，反映了拍摄特写程度及图像整体分辨率。", bold_prefix="1. 原始人脸感知面积 (face_area)：")
    add_body("由于面积作为二次方特征，其右偏分布和数值范围极其巨大，直接输入模型会导致梯度震荡。我们对其执行了对数变换 np.log1p(face_area)。变换后，该特征的偏度大幅下降，分布逼近完美的钟形正态分布，极大地契合了敏感分类算法的连续输入假设，能显著提升模型的收敛速度。", bold_prefix="2. 对数变换人脸面积 (face_area_log1p)：")
    add_body("计算公式为 width / height。数据表明人脸框宽高比均值高度集中在 0.724 附近。该特征精确反映了人脸的轮廓长宽比例，人脸普遍纵向偏长符合人类解剖学特征。在计算过程中，我们通过 replace(0, np.nan) 预防了除零异常，并用中位数 1.0 对极少数异常行进行了安全保护。", bold_prefix="3. 人脸宽高比 (aspect_ratio)：")
    add_body("通过两点间欧式距离公式计算左右眼中心坐标的空间像素距离。作为面部横向比例的骨架级特征，双眼间距对于判断面部尺度、人脸朝向及某些生理特征具备不可替代的支撑作用。", bold_prefix="4. 瞳孔（双眼）欧式间距 (eye_distance)：")
    add_body("计算左右嘴角坐标之间的欧氏距离。该特征均值约为 34.4 像素。左右嘴角横向拉伸宽度是面部肌肉“微笑”状态下最直接、最核心的物理外在投影，在微笑预测任务中具有决定性的解释效用。", bold_prefix="5. 嘴角横向（嘴巴）宽度 (mouth_width)：")
    add_body("先计算两眼 X、Y 坐标的中点，随后计算鼻尖关键点到该双眼中点的欧式距离。该特征精确量化了人脸“中庭”的纵向伸展长度，对于区分不同脸型、不同族群特征以及姿态具有很好的辨识度。", bold_prefix="6. 鼻尖到双眼中点距离 (nose_to_eyes)：")
    add_body("先计算左右嘴角的中点坐标，然后计算鼻尖关键点到该嘴巴中点的空间像素距离。该特征描述了面部下庭中，人中区域到嘴唇中点的纵向拓扑距离，是刻画下半人脸空间紧凑度的高效指标。", bold_prefix="7. 鼻尖到嘴唇中点距离 (nose_to_mouth)：")
    add_body("计算公式为 eye_distance / mouth_width。这是一个无量纲（无像素尺度干扰）的相对比例特征，当人脸微笑时嘴角拉宽，该比例分母变大，导致比值显著下降；当人脸闭嘴或抿嘴时，该比值偏高。该比值特征能有效消除原始图像尺度缩放对人脸分类器的负向干扰。", bold_prefix="8. 眼嘴间距相对比例 (eye_mouth_ratio)：")

    add_heading_2("4.2 统计与身份衍生特征")
    add_body(
        "通过对 202,599 条身份标注进行 groupby 聚合，计算出每个 Identity ID 在整个 CelebA 数据集中被采样的总图片数量。该特征均值为 19.9 张，最大单人采集量为 35 张。该特征直观反映了每个特定明星在原始数据集中的信息饱和度，是评估身份识别中过拟合风险的重要参数。",
        bold_prefix="- 身份出现频率 (id_frequency)："
    )
    add_body(
        "这是一个布尔标记特征，专门用于标记 id_frequency 严格等于 1 的样本。统计表明，10,177 个独立明星身份中，有 44 个身份在整个数据集中仅仅存在一张孤立照片。这种“一次性样本”在后续交叉验证（Cross-Validation）或身份分类任务中极难进行正常的模型学习与评测，该特征能让分类器安全排除或对该类孤立点进行特殊路由。",
        bold_prefix="- 孤立身份样本标记 (is_single_image_identity)："
    )

    add_heading_2("4.3 标签泄漏防护（Target Leakage Prevention）★")
    add_body(
        "在机器学习建模中，标签泄漏是导致模型在测试集上产生“虚高准确率”但在线预测完全失效的致命杀手。在构建衍生统计特征正面属性计数（positive_attr_count，量化人脸携带的正面特征总数）时，"
        "我们敏锐地察觉到，若在 40 个候选属性中直接求和，会无意间将我们要预测的目标列 Smiling 的二值加入到该计数中。这样，模型会通过“该计数是否含有微笑分量”反向推理出微笑状态，从而导致严重的泄漏。"
        "为此，我们对特征计算逻辑进行了深度重构：**在构建 positive_attr_count 特征时，显式将目标 Smiling 属性剔除在累加计算范围之外**，仅对其余 39 个正面人脸特征（如 Attractive、Arched_Eyebrows 等）进行统计。"
        "此外，我们将这 40 个属性的 -1/1 原始编码通过线性映射转换成了更符合经典统计模型输入的 0/1 标准编码。在特征工程生成的候选特征集与选择矩阵中，**我们严厉禁止 Smiling 参与特征选择，将其彻底隔离为独立的标签 Y 列**，从物理架构上彻底杜绝了任何潜在的标签信息泄漏隐患。"
    )

    add_heading_1("五、 特征选择与多重共线性处理")
    add_body(
        "经过前期的特征抽取，合并宽表共产生了高达 54 个维度庞大的候选特征集合（39个 0/1 标准属性特征 + 12个几何物理衍生特征 + 3个统计衍生特征）。"
        "根据奥卡姆剃刀原理及线性分类模型的稳定性需求，特征空间越精简，模型的泛化性能越强。为此，我们实施了严密的特征双重过滤算法："
    )
    add_heading_2("5.1 低方差特征过滤")
    add_body(
        "我们对 54 个候选特征计算了总体方差 $Var$，并设定了低方差过滤阈值 $Var \\le 10^{-5}$。该步骤旨在剔除在所有 202,599 个样本中取值几乎恒等、"
        "无法提供任何分类区分度的无效特征。过滤矩阵扫描结果表明：54 个候选特征的总体方差均显著高于该阈值（即使是极低频的属性如秃头 Bald，其方差仍有 0.0219），"
        "说明所有手工构建的衍生特征与标准属性均具备合格的统计区分度，第一轮低方差过滤中没有特征被删除。"
    )
    add_heading_2("5.2 极高相关性（多重共线性）剔除")
    add_body(
        "多重共线性会导致回归系数估计的方差增大，严重破坏线性回归、Logistic 回归及朴素贝叶斯分类器的参数稳定性。我们对特征相关性矩阵进行对称三角化扫描，"
        "并将 Pearson 相关性绝对值阈值 $r$ 设为极高相关的 $0.95$。扫描发现："
    )
    add_body(
        "由于人脸对齐裁剪的比例非常恒定，边界框的高度 height 与宽度 width、以及眼距、中庭长度等表现出近乎完美的线性比例，相关系数远超 0.95 门槛。由于 width 的代表性更强，为了消除多重共线性，我们决定剔除相对冗余的空间高度列 height，由 width 独占空间宽度尺度代表。",
        bold_prefix="- 人脸边界框高度 (height)："
    )
    add_body(
        "人脸面积 face_area（即宽 * 高）与经对数缩放后的面积 face_area_log1p 呈现高度的非线性单调映射，其 Pearson 相关系数达到了 0.98，属于高度信息重复。由于对数面积 face_area_log1p 的偏度更低，能让线性回归等模型更好地在低偏度下训练，我们决定果断剔除原始的 face_area，保留对数面积 face_area_log1p 充当面积因子代表。",
        bold_prefix="- 原始感知面积特征 (face_area)："
    )
    add_body(
        "在剔除上述 2 个存在严重多重共线性风险的特征后，我们将特征空间精准压缩至 **52 个黄金输入特征**，并输出为精炼的 celeba_selected_features.csv 核心数据集。该表仅包含 image_id、Smiling 目标列以及 52 个高质量无冗余特征，达到了最精简、最强泛化的学术建模标准。"
    )

    add_heading_2("5.3 黄金特征与微笑目标的相关性诊断")
    add_body(
        "为了揭示特征与预测目标 Smiling 的直观关联程度，我们对 52 个筛选特征计算了与 Smiling 的 Pearson 相关性并进行降序排列，其高度显著的前五特征表现出了令人信服的 physiological (生理学) 和解剖学契合性：\n"
        "  1. mouth_width (嘴巴宽度): 相关性高达 r = 0.7218。这是典型的“微笑拉伸效应”，微笑会导致两侧口轮匝肌收缩，嘴角外扩，使得嘴巴宽度在几何像素上显著变宽，属于头号微笑判别特征；\n"
        "  2. High_Cheekbones (高颧骨属性): 相关性达 r = 0.6835。人类在微笑时，提口角肌和颧大肌会产生上提，使得面部的颧骨脂肪垫外显突出，导致“高颧骨”属性正例比例随微笑大幅上升；\n"
        "  3. eye_mouth_ratio (眼嘴比): 相关性呈强烈的负相关 r = -0.6060。这由于微笑使分母 mouth_width 急剧变大，而双眼瞳距属于颅骨硬特征基本恒定，导致眼嘴比产生极显著的单调下降。这一无量纲特征是完美的负向微笑指示器；\n"
        "  4. Mouth_Slightly_Open (嘴微张): 相关性为 r = 0.5364。大部分微笑动作均伴随着嘴角微张，露出牙齿，该属性提供了强有力的概率支持；\n"
        "  5. eye_distance (双眼间距): 相关性为 r = 0.4706。眼部括约肌在微笑时收缩，导致眼裂横向拉伸，瞳距在二维投影上呈现出微弱的随动增宽分布。"
    )

    add_heading_1("六、 探索性数据分析 (EDA) 与可视化展现")
    add_body(
        "为了深入了解预处理后的数据集，我们使用 Matplotlib 开发了八张高标准的可视化图表，并输出保存于 D:\\PythonProject3\\机器学习期末考核\\第9章数据预处理\\figures 目录下。对这八张核心图表的专业统计解读如下："
    )

    add_heading_2("6.1 目标标签 Smiling 分布直方图")
    add_figure("ch9_week12_01_smiling_distribution.png", "图 1: Smiling (微笑) 目标标签分布直方图")
    add_body(
        "图 1 展示了 202,599 个样本中，Smiling 属性的二值频数分布情况。统计表明，不微笑样本占 104,921 条 (比例约为 51.8%)，"
        "微笑样本占 97,678 条 (比例约为 48.2%)。这个近乎 1:1 的正负样本比（接近完美的对称分布）表明：CelebA 数据集在收集微笑特征时"
        "具备极佳的类别均衡度。在下周建模中，我们不需要引入 SMOTE 过采样、不平衡欠采样或调整代价敏感权重，使用最常规的"
        "交叉熵损失即可获得无偏置的分类决策边界，避免了模型在某类上的预测盲区。"
    )

    add_heading_2("6.2 39 个面部属性的正例比例图")
    add_figure("ch9_week12_02_attribute_positive_rates.png", "图 2: 39 个面部属性正例率横向柱状图")
    add_body(
        "图 2 对除 Smiling 外的 39 个二值属性正例比例（取值为 1 的概率）进行了全局降序排列。结果表现出极其严重的不均衡长尾：\n"
        "  - No_Beard（无胡须）的正例比例最高，达到了惊人的 83.5%，反映了大部分入选明星的人像均是干净的面容；\n"
        "  - Young（年轻）属性也非常高，占 77.4%，这揭示了该数据集存在较强的年龄偏置，年轻面孔占据绝对主导；\n"
        "  - 与之相反的是，Bald（秃头）比例极度稀缺，仅占 2.2%，Mustache（八字胡）仅占 4.2%，Double_Chin（双下巴）也仅占 4.6%。"
        "这警示我们，如果下周要拓展到多属性多标签分类，在预测这些极度稀有的不平衡特征时，传统的分类器极易陷入“全部预测为0”的惰性陷阱，"
        "必须引入特殊的类别加权（Class Weight）进行算法干预。"
    )

    add_heading_2("6.3 39 个属性 Pearson 相关性矩阵热力图")
    add_figure("ch9_week12_03_attribute_correlation_heatmap.png", "图 3: 39 个面部属性 Pearson 相关性矩阵热力图")
    add_body(
        "图 3 是一个 39 * 39 的大型皮尔逊相关系数对称共轭热力矩阵，采用红蓝高对比渐变着色，直观展现了面部各种软硬件属性之间的潜在共生或互斥关系：\n"
        "  - **美妆共生三角区**：在热力图右下角，Heavy_Makeup（浓妆）与 Wearing_Lipstick（涂口红）具有高达 0.802 的强正相关系数，且它们均与 Wearing_Earrings（戴耳环）、Attractive（有吸引力）高度绑定。这展示了强烈的女性日常美妆共生规律；\n"
        "  - **性别美妆互斥区**：Male（男性）与 Wearing_Lipstick 相关性呈现极强的负相关 -0.789，与 Heavy_Makeup 为 -0.725，表明美妆属性在数据集中是判别女性性别的极强负向依据；\n"
        "  - **胡须随动群**：Goatee（山羊胡）、Mustache（八字胡）和 Sideburns（鬓角）之间相关性高达 0.55~0.68，而它们与 No_Beard 均表现出强烈的单调负相关。这属于典型的生物特征随动群，胡须的生长是整体且伴生的。"
    )

    add_heading_2("6.4 核心几何衍生特征分布直方图")
    add_figure("ch9_week12_04_geometric_distributions.png", "图 4: 核心几何衍生特征分布频数直方图")
    add_body(
        "图 4 精细刻画了 6 个手工几何特征（已通过 3 倍 IQR 平滑截断）在 202,599 样本中的分布曲线：\n"
        "  - **width 与 height**：截断后完美摆脱了万级分辨率大图的影响，在 [100, 350] 像素区间内呈现平滑的右偏正态化趋势，符合日常摄像中人脸尺寸的主流拍摄视角分布；\n"
        "  - **face_area_log1p**：相比于右偏尾巴极其拉长的原始面积特征，对数化后的分布显示出了极度优美、完美的正态分布形态。这大大满足了诸如 SVM、多层感知机这类对特征尺度敏感模型的假设，有利于权重平滑更新；\n"
        "  - **mouth_width**：嘴角宽度直方图在均值 34.4 附近隐约显现出“双峰随动”的微弱趋势。在 30 像素和 38 像素处存在两个局部的频数汇聚区，这正是微笑和非微笑状态下口部宽度分离趋势的统计学例证。"
    )

    add_heading_2("6.5 核心几何衍生特征箱线图")
    add_figure("ch9_week12_05_geometric_boxplots.png", "图 5: 核心几何衍生特征分布箱线图")
    add_body(
        "图 5 的 6 维度平行箱线图直观评估了 3 倍 IQR 数据清洗裁剪的实际成效。由于我们在前置处理中去除了极少数由于标注错误产生的 0 值尺寸，"
        "并且对超出 upper_bound 的极大值实施了上限截断，因此箱线图中的主体波动区间表现得极其紧凑和规整。双眼间距 eye_distance 的 75% 分位数"
        "高度集中在 40 像素以内，嘴唇宽度 mouth_width 的 IQR 四分位间距也高度收窄。这从数据科学的角度证明：经过清洗裁剪后的几何衍生特征，"
        "消除了随机拍摄缩放噪声（Scale Noise）和极端离群噪点（Outlier Noise），整体处于极其符合生理统计的物理分布带内。"
    )

    add_heading_2("6.6 不同性别下主要人脸属性正例率对比图")
    add_figure("ch9_week12_06_gender_attribute_compare.png", "图 6: 不同性别面部主要属性正例率对比柱状图")
    add_body(
        "图 6 专门将数据集按 Male 字段分为男女两组，并在 12 个社会学、生理学显著特征上对比了两组的正例率。该对比柱状图揭示了极强的性别分化现象：\n"
        "  - **女性主导属性**：女性在 Wearing_Lipstick（涂口红，正例率达 92%）、Heavy_Makeup（浓妆，达 76%）以及 Wearing_Earrings（戴耳环，达 45%）上表现出压倒性优势，几乎成为女性的显著统计学标签；\n"
        "  - **男性主导属性**：男性在 Goatee（山羊胡，12%）、Mustache（八字胡，8%）和 Sideburns（鬓角，11%）上完全独占，女性在胡须特征上统计学正例率为 0。此外，男性在 Big_Nose（大鼻子）上的正例率也明显偏高；\n"
        "  - **性别对称属性**：有趣的是，Smiling（微笑）在男女两组中的正例比例（女性约为 51%，男性约为 44%）表现得相对均衡，Young（年轻）在男女中的比例也极为相似。这说明微笑和年轻属于全人类跨性别的共同面部状态，不存在严重的性别偏置干扰。"
    )

    add_heading_2("6.7 统计衍生特征分布直方图")
    add_figure("ch9_week12_07_stat_feature_distributions.png", "图 7: 正面属性计数与身份样本频率频数分布直方图")
    add_body(
        "图 7 分别探究了正面特征丰度和人物采样密度的统计分布：\n"
        "  - **正面属性累加计数 (positive_attr_count)**：剔除目标 Smiling 后的 39 个属性求和，呈现出均值约为 9.0、标准差约为 2.1 的完美单峰对称正态分布。这说明该数据集中的明星面孔，平均每张人脸会同时具备 9 个正面积极特征（如吸引力、面部干净、大眼等），且极少有人面具超过 15 个或少于 4 个正面属性。该特征是一维高度压缩的脸部吸引力与表现力综合指标；\n"
        "  - **明星采样频率分布 (id_frequency)**：图 7 右侧显示，明星的重复出镜频率具有极高的中段集中性，主要高频波动于 [15, 30] 张图片之间，均值为 19.9 张。这种采样设计非常有利于需要“同一个人、多张不同姿态角度”的人脸身份识别任务（Face Recognition），说明 CelebA 在建立明星采样时经过了精密的样本均衡质控。"
    )

    add_heading_2("6.8 对数人脸面积与双眼间距之散点关系图")
    add_figure("ch9_week12_08_area_eye_scatter.png", "图 8: 人脸对数面积与双眼间距散点关系图（按微笑标签着色）")
    add_body(
        "图 8 采用双变量联合散点图（Bivariate Scatter Plot）对 5,000 个随机采样的观测样本进行了空间相关性分析，横轴为对数人脸面积 face_area_log1p，"
        "纵轴为瞳孔眼距 eye_distance，散点按 Smiling（微笑为红，非微笑为蓝）进行两色着色。从空间分布上看，该图展现出了非凡的几何学内在逻辑：\n"
        "  - **右倾单调关联带**：散点在空间中呈高度紧密的右倾上升线性带。这是极佳的尺度物理随动规律——当图像中人脸特写面积越大（横轴大），两眼之间的绝对像素坐标距离也必然成正比例增大。这证实了我们的距离计算代码与边界框尺度完美一致，无空间错位；\n"
        "  - **微笑分布错位现象**：若在相同横轴（相同人脸面积）下切片观察，我们可以清晰地看到：红色（微笑）的散点相比蓝色（非微笑）散点，其整体重心呈现向右和向上的微弱位移。这在生理学上揭示出：在相同人脸大小的特写中，微笑时由于颧骨提升、口轮匝肌横向拉扯，会导致面部横向空间在镜头二维投影中被微幅整体撑大。该精细规律在图像底层特征上表现为了瞳距和嘴宽的双重轻微变大，直接论证了双变量交叉特征对微笑具有更强的空间协同判别效能。"
    )

    add_heading_1("七、 结论与后续建模规划 (Week13 衔接说明)")
    add_body(
        "通过本周（Week12）针对 202,599 条超大规模 CelebA 标注记录的高标准处理，我们在不额外解压数十 GB 超大图片压缩包、"
        "不浪费任何磁盘和算力资源的情况下，完成了 100% 完美的无损清洗、高标准对齐合并和高阶特征工程，取得了极其显著的阶段性预处理成果："
    )
    add_body(
        "利用 image_id 健壮清洗并打通了 Attributes、Identity、BBox、Landmarks 四张大表，以 100% 精准关联关联出合并宽表。通过物理极值修复、中位数自适应防御以及“3倍 IQR 统计截断”，彻底平滑了 6,000 余条由分辨率差异带来的长尾几何异常，生成了高纯度、低噪声的结构化基础数据。",
        bold_prefix="1. 稳健清洗与对齐合并成效："
    )
    add_body(
        "手工构建了 8 个基于人脸物理拓扑的衍生特征，引入了 face_area_log1p 降低偏度，设计了无量纲比值 eye_mouth_ratio 消除原始特写缩放噪声。**极其关键的是，在 positive_attr_count 特征抽取中剔除了 Smiling 列，并在特征矩阵中全面隔离目标 Smiling 属性**，实现了全管道级的“标签泄漏零容忍”，彻底杜绝了模型在下周学习时的作弊和虚高表现。",
        bold_prefix="2. 高阶特征工程与标签泄漏防护："
    )
    add_body(
        "通过低方差和 $|r| > 0.95$ 极度高共线性过滤器，自动剔除了冗余的高度列 height 及原始面积列 face_area，成功在 54 个高维特征中锁定了 52 个高质量、独立性强、生理学契合度完美的“黄金输入特征”，输出了高度提炼精简的 celeba_selected_features.csv 数据集。",
        bold_prefix="3. 特征降维与共线性过滤成效："
    )
    add_body(
        "本周生成的最终产物 celeba_merged_cleaned.csv、celeba_selected_features.csv、feature_groups.json 及特征清单 feature_list.txt 已完整保存至 D:\\PythonProject3\\机器学习期末考核\\第9章数据预处理\\processed_data 目录。其数据接口、特征名称、数据格式均与下周的建模训练脚本 train_models_ch9.py 达到了 100% 完美的向后兼容。下周，我们可以直接将预处理好的 52 个黄金特征喂入逻辑回归（Logistic Regression）和随机森林（Random Forest）分类器，高精度地直接发起微笑判别建模，保证分类精度和工程落地表现！",
        bold_prefix="4. 下周（Week13）建模衔接："
    )

    doc.save(OUTPUT_DOCX)
    print(f"Word报告生成成功。已保存至: {OUTPUT_DOCX}")


if __name__ == "__main__":
    main()
