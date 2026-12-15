#!/usr/bin/env python3
"""Static acceptance contract for the first MM-AIR native desktop surface."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "tests"))
from air_root import air_root
AIR_ROOT = air_root()
UI = ROOT / "desktop.ui"
CSS = ROOT / "desktop.css"
MAIN = ROOT / "main.ai"
GENERATE = ROOT / "generate.ai"
CHARACTER_SHEET = ROOT / "character_sheet.ai"
CHARACTER_SWAP = ROOT / "character_swap.ai"
MASKED_EDIT = ROOT / "masked_edit.ai"
MASKED_RUNTIME = ROOT / "masked_runtime.ai"
OUTPAINT = ROOT / "outpaint.ai"
OUTPAINT_RUNTIME = ROOT / "outpaint_runtime.ai"
PROMPT_LAB = ROOT / "prompt_lab.ai"
SAM3_ROOT = AIR_ROOT / "toolkits/sam3"
AUTO_MASK = SAM3_ROOT / "mask.ai"
SAM3_NATIVE = SAM3_ROOT / "native/air_sam3.cpp"
SAM3_EXPORTS = SAM3_ROOT / "native/air_sam3.map"
MOVIE_PROJECT = ROOT / "movie_project.ai"
PROJECT = ROOT / "air.project.json"
HAND_RUN = ROOT / "tests/hand-run.txt"
SAM3_CMAKE = SAM3_ROOT / "CMakeLists.txt"

tree = ET.parse(UI)
objects = tree.findall(".//object")
ids = [node.attrib["id"] for node in objects if "id" in node.attrib]
assert len(ids) == len(set(ids)), "GtkBuilder IDs must be unique"

for selector in ("h3_profile_list", "h3_projection_list", "h3_attention_list"):
    model = tree.find(f".//object[@id='{selector}']")
    assert model is not None, selector
    first = model.find("./items/item")
    assert first is not None and first.text.startswith("Select "), (
        f"{selector} must fail closed instead of selecting runtime policy")

for selector in ("gen_conditioner_projection", "gen_transformer_projection",
                 "gen_attention"):
    assert tree.find(f".//object[@id='{selector}']") is not None, selector

assert [item.text for item in tree.findall(
    ".//object[@id='qwen_image_resolution_list']/items/item")] == [
    "1:1 · 2048×2048", "4:3 · 2400×1792", "3:4 · 1792×2400",
    "3:2 · 2528×1696", "2:3 · 1696×2528", "16:9 · 2752×1536",
    "9:16 · 1536×2752", "Custom"]
assert [item.text for item in tree.findall(
    ".//object[@id='qwen_image_scheduler_list']/items/item")] == [
    "Creator Dynamic Flow", "Linear Flow"]
assert [item.text for item in tree.findall(
    ".//object[@id='qwen_image_sampler_list']/items/item")] == [
    "Euler", "RES 2M", "RES 3M", "RES 2S", "RES 3S", "RES 5S", "DEIS 2M",
    "DEIS 3M", "DPM++ 2M", "DPM++ 2S", "DDIM"]
assert [item.text for item in tree.findall(
    ".//object[@id='image_sampler_list']/items/item")] == [
    "Default", "RES 2M", "RES 3M", "RES 2S", "RES 3S", "RES 5S", "DEIS 2M",
    "DEIS 3M", "DPM++ 2M", "DPM++ 2S", "DDIM", "Euler"]
assert [item.text for item in tree.findall(
    ".//object[@id='sampler_schedule_list']/items/item")] == [
    "Default", "Beta 57", "Bong tangent"]
for control in ("qwen_image_schedule", "qwen_image_eta", "qwen_image_bongmath",
                "qwen_edit_schedule", "qwen_edit_eta", "qwen_edit_bongmath",
                "gen_image_sampler", "gen_image_schedule", "gen_image_eta",
                "gen_image_bongmath"):
    assert tree.find(f".//object[@id='{control}']") is not None, control

for control in ("gen_qwen_sampling", "qwen_image_resolution",
                "qwen_image_scheduler", "qwen_image_sampler",
                "qwen_image_steps"):
    assert tree.find(f".//object[@id='{control}']") is not None, control

for control in ("gen_krea_sampling", "krea_resolution", "krea_scheduler",
                "krea_sampler", "krea_steps"):
    assert tree.find(f".//object[@id='{control}']") is not None, control

for h3_only in ("gen_h3_core_group", "gen_h3_geometry_group",
                "gen_h3_runtime_group"):
    assert tree.find(f".//object[@id='{h3_only}']") is not None, h3_only

for common in ("gen_seed_group", "gen_output_summary_group", "gen_output_group"):
    assert tree.find(f".//object[@id='{common}']") is not None, common

assert "qwen_image_contract.resolution(qwen_image_resolution_index)" in MAIN.read_text(encoding="utf-8")
assert "if qwen_image_resolution_index==0" not in MAIN.read_text(encoding="utf-8"), (
    "Qwen resolution geometry must come from the AIR model contract")

for frame_picker in ("choose_reference", "choose_last_reference"):
    assert tree.find(f".//object[@id='{frame_picker}']") is not None, frame_picker

# Every primary media-ingress control must retain the native drop-target class.
# This guards the picker-only regression while still allowing click-to-browse.
for drop_target in (
    "gen_swap_choose_source", "gen_swap_add_character", "gen_add_visual",
    "gen_add_audio", "choose_reference", "choose_last_reference",
    "choose_opening", "choose_ending", "movie_add_reference",
    "movie_add_character",
    "edit_choose_source", "qwen_edit_choose_source", "gen_add_lora",
):
    widget = tree.find(f".//object[@id='{drop_target}']")
    assert widget is not None, drop_target
    assert widget.find("./style/class[@name='drop-target']") is not None, (
        f"{drop_target} must accept native file drops")

ui = UI.read_text(encoding="utf-8")
css = CSS.read_text(encoding="utf-8")
main = MAIN.read_text(encoding="utf-8")
generate = GENERATE.read_text(encoding="utf-8")
h3_deployment = (AIR_ROOT / "stdlib/inference/h3/deployment.ai").read_text(encoding="utf-8")
character_sheet = CHARACTER_SHEET.read_text(encoding="utf-8")
character_swap = CHARACTER_SWAP.read_text(encoding="utf-8")
masked_edit = MASKED_EDIT.read_text(encoding="utf-8")
masked_runtime = MASKED_RUNTIME.read_text(encoding="utf-8")
outpaint = OUTPAINT.read_text(encoding="utf-8")
outpaint_runtime = OUTPAINT_RUNTIME.read_text(encoding="utf-8")
prompt_lab = PROMPT_LAB.read_text(encoding="utf-8")
auto_mask = AUTO_MASK.read_text(encoding="utf-8")
sam3_native = SAM3_NATIVE.read_text(encoding="utf-8")
sam3_exports = SAM3_EXPORTS.read_text(encoding="utf-8")
movie_project = MOVIE_PROJECT.read_text(encoding="utf-8")
sam3_cmake = SAM3_CMAKE.read_text(encoding="utf-8")

assert "PNG / JPEG / WebP" in ui
assert "Add images or videos (or drop them here)" in ui
assert "parameters.qwen_condition_image" in main
assert "ordered Qwen Image Edit images · PNG, JPEG, or WebP" in main
assert "ordered Qwen Image Edit PNGs" not in main

# Model switching and parameter search share one complete-group visibility
# policy.  Keep model_widgets from growing a second, drifting list of toggles.
model_widgets_source = main[main.index("fn model_widgets"):main.index("fn clear_swap_source_ui")]
assert 'filter_parameters(session,"",model,swap_mode)' in model_widgets_source
for group in ("gen_seed_group", "gen_h3_core_group", "gen_krea_sampling",
              "gen_qwen_sampling",
              "gen_h3_geometry_group", "gen_output_summary_group",
              "gen_sources_group", "gen_h3_runtime_group", "gen_output_group"):
    assert f'"{group}","visible"' not in model_widgets_source, (
        f"{group} visibility must be owned only by filter_parameters")

# Each model owns an explicit sampling panel. This catches the prior regression
# where Krea's steps, sampler, scheduler and resolution disappeared from the UI.
filter_source = main[main.index("fn filter_parameters"):main.index("fn model_widgets")]
assert '"gen_krea_sampling","visible",krea' in filter_source
for control in ("krea_resolution", "krea_scheduler", "krea_sampler", "krea_steps"):
    assert tree.find(f".//object[@id='{control}']") is not None
for control in ("qwen_image_resolution", "qwen_image_scheduler",
                "qwen_image_sampler", "qwen_image_steps"):
    assert tree.find(f".//object[@id='{control}']") is not None

# Generate layout and controls must not shift or silently regress by model.
rail = tree.find(".//object[@id='gen_parameter_scroll']")
assert rail is not None
props = {p.attrib.get("name"): p.text for p in rail.findall("property")}
assert props.get("width-request") == "300"
assert props.get("min-content-width") == "300"
assert props.get("max-content-width") == "300"
duration = tree.find(".//object[@id='gen_duration']")
assert duration is not None and duration.find("property[@name='digits']").text == "3"
duration_adjustment = tree.find(".//object[@id='gen_duration_adjustment']")
duration_props = {p.attrib.get("name"): p.text for p in duration_adjustment.findall("property")}
assert float(duration_props["lower"]) <= 4/24+1e-12
assert float(duration_props["upper"]) >= 4294967295/24
assert float(duration_props["step-increment"]) <= 1/24+1e-12
expected_h3_defaults = {
    "gen_task": "0", "gen_profile": "7",
    "gen_conditioner_projection": "2",
    "gen_transformer_projection": "2", "gen_attention": "3",
}
for control, expected in expected_h3_defaults.items():
    widget = tree.find(f".//object[@id='{control}']")
    assert widget is not None
    assert widget.find("property[@name='selected']").text == expected

pi_h3 = tree.find(".//object[@id='gen_use_pi_h3']")
assert pi_h3.get("class") == "GtkCheckButton"
assert pi_h3.find("property[@name='active']") is None
assert tree.find(".//object[@id='gen_pi_h3_steps']/property[@name='selected']").text == "0"
assert 'if pi_h3_request {pi_h3_profile} else {profile_index}' in main

# Text encoder choice of H3 Base text to video: the 32B encoder is the default; the key strength starts at 1.
text_encoder = tree.find(".//object[@id='gen_text_encoder']")
assert text_encoder.get("class") == "GtkDropDown"
assert text_encoder.find("property[@name='selected']").text == "0"
assert [item.text for item in tree.find(".//object[@id='h3_text_encoder_list']/items")] == ["Qwen3-VL 32B", "Plato's Key"]
assert tree.find(".//object[@id='gen_text_key_strength_adjustment']/property[@name='value']").text == "1"
assert tree.find(".//object[@id='gen_text_key_strength']") is not None
for row in (44, 45):
    assert tree.find(f".//object[@id='settings_path_{row}']") is not None
    assert tree.find(f".//object[@id='settings_browse_{row}']") is not None
# Settings rows are matched to settings.keys() by position: one entry per key, in order, and no extra.
settings_source = (ROOT / "settings.ai").read_text(encoding="utf-8") if "ROOT" in globals() else open("settings.ai", encoding="utf-8").read()
settings_keys = re.findall(r'"([A-Z][A-Z0-9_]+)"', settings_source[settings_source.index("pub fn keys("):settings_source.index("pub fn index(")])
for row in range(len(settings_keys)):
    assert tree.find(f".//object[@id='settings_path_{row}']") is not None, ("settings row missing", row, settings_keys[row])
assert tree.find(f".//object[@id='settings_path_{len(settings_keys)}']") is None
assert settings_keys[-1] == "MM_AIR_DEFAULT_LORAS"
assert 'parameters.encode_h3_refined(request,generate_loras,text_key_request,text_key_strength,' in main
# H3-Image reference pack: no pack chosen at first, strength 1, Clear and Strength unusable until a pack is chosen.
assert tree.find(".//object[@id='gen_h3image_pack_group_expander']/property[@name='label']").text == "Reference pack"
assert tree.find(".//object[@id='gen_h3image_pack_name']/property[@name='label']").text == "None"
assert tree.find(".//object[@id='gen_h3image_pack_choose']/property[@name='label']").text == "Choose"
assert tree.find(".//object[@id='gen_h3image_pack_clear']/property[@name='sensitive']").text == "false"
assert tree.find(".//object[@id='gen_h3image_pack_strength']/property[@name='sensitive']").text == "false"
pack_strength = tree.find(".//object[@id='gen_h3image_pack_strength_adjustment']")
assert pack_strength.find("property[@name='lower']").text == "0" and pack_strength.find("property[@name='upper']").text == "1"
assert pack_strength.find("property[@name='value']").text == "1"
assert 'struct.set(request,generate_pack_strength,field=pack_strength)' in main
assert tree.find(".//object[@id='gen_h3image_pack_make']/property[@name='label']").text == "Make from pictures"
assert 'task.spawn(work,fn=h3image.make_pack)' in main
assert 'array.push(form.packs,wanted)' in (ROOT / "h3image.ai").read_text(encoding="utf-8")
assert 'generation.enable_text_key(job, text_key_strength)' in main
assert 'generation.schedule_of(h3_presets, request.profile)' in main

# Qwen edit must expose the creator-supported ordered 1..10 source path and
# selectable generation settings; fixed seed-42 recipe text is forbidden.
for control in ("qwen_edit_references", "qwen_edit_remove_source",
                "qwen_edit_clear_sources", "qwen_edit_resolution",
                "qwen_edit_scheduler", "qwen_edit_sampler", "qwen_edit_steps",
                "qwen_edit_seed", "qwen_edit_seed_randomize", "qwen_edit_seed_random",
                "qwen_edit_width", "qwen_edit_height", "movie_width", "movie_height"):
    assert tree.find(f".//object[@id='{control}']") is not None, control
assert "2048×2048 · 40 steps · seed 42" not in ui
assert "run_request_images_adapted" in generate
assert "array.len(qwen_edit_references)>=edit_limit(qwen_edit_fibo,qwen_edit_h3image,qwen_edit_ph3image,qwen_edit_ideogram)" in main
for seed_id in ("gen_seed", "qwen_edit_seed"):
    seed_widget = tree.find(f".//object[@id='{seed_id}']")
    assert seed_widget.find("property[@name='text']").text == "Random"
for random_id in ("gen_seed_random", "qwen_edit_seed_random"):
    random_widget = tree.find(f".//object[@id='{random_id}']")
    assert random_widget.find("property[@name='active']").text == "true"
assert "generate_random_seed=desk.boolean(event" in main
assert 'if id=="qwen_edit_seed_random"' in main

# Results are image-first and actionable: no filename/path labels, expanded
# preview on click, and recoverable Trash removal.
for control in ("result_fullscreen", "result_fullscreen_picture",
                "result_fullscreen_close", "gen_delete_result"):
    assert tree.find(f".//object[@id='{control}']") is not None, control
assert 'codec.field_text(command, "label", struct.borrow(tile, field=label))' in main
assert 'desktop_files.trash_file' in main
assert 'proc.check(["gio","trash"' not in main

# Sending an image-model result to H3 must restore H3's independently saved
# geometry. Qwen and Krea resolutions belong to their source generation only.
use_as_h3 = main[main.index('if id == "gen_use_image_reference"'):
                 main.index('if id == "gen_visual_earlier"')]
# Every PNG model (Krea, Qwen-Image, MOSS-Image, Fibo 2.0) is one test.
assert 'parameters.image_model(model_index)' in use_as_h3
for assignment in (
    'width = saved_h3_width', 'height = saved_h3_height',
    'seconds = saved_h3_seconds', 'resolution_index = saved_h3_resolution',
):
    assert assignment in use_as_h3, (
        f"Use-as-H3-reference must restore H3 state: {assignment}")
assert 'geometry_widgets(session,width,height,seconds,false,false)' in use_as_h3, (
    "Use-as-H3-reference must refresh the visible output after H3 owns the UI")

# The creator decoder bundle preserves selected F32 tensors that are not in
# the official FP16 encoder source. Keep those two checkpoint lifetimes and
# paths distinct at the in-process H3 session boundary.
assert 'h3_deployment.sources(deployment_roots' in generate
assert 'video_vae_checkpoint: under(c, struct.borrow(l, field=video_vae))' in h3_deployment
assert 'video_decoder_aux_checkpoint: under(d, struct.borrow(l, field=video_decoder_aux))' in h3_deployment

# MM-Air is built by airproj from air.project.json. Every test file is either declared
# there (targets.bin built, targets.test built and run, targets.check verified only) or, for
# scripts, listed in tests/hand-run.txt, which also says what every hand-run program needs.
# No test can sit in the repository unseen by any check.
import json
project = json.loads(PROJECT.read_text(encoding="utf-8"))
declared = {entry["entry"] for kind in project["targets"].values() for entry in kind}
for entry in sorted(declared):
    assert (ROOT / entry).is_file(), f"air.project.json names a missing file: {entry}"
hand_run = [line.split("|")[0].strip() for line in HAND_RUN.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")]
assert len(hand_run) == len(set(hand_run)), "tests/hand-run.txt lists a file twice"
for name in hand_run:
    assert (ROOT / name).is_file(), f"tests/hand-run.txt names a missing file: {name}"
    # A hand-run AIR program is a `targets.check` entry: airproj verifies it with every other
    # entry point and never builds it. Scripts are only listed.
    if name.endswith(".ai"):
        assert name in {entry["entry"] for entry in project["targets"].get("check", [])}, (
            f"{name} must be declared under targets.check")
    else:
        assert name not in declared, f"{name} is both declared and listed as hand-run"
helpers = {"tests/air_root.py", "tests/hand-run.txt", "tests/h3_presets_fixture.ai",
           "tests/ui-text-baseline.txt"}
present = {f"tests/{p.name}" for p in (ROOT / "tests").iterdir() if p.is_file()}
present |= {p.name for p in ROOT.glob("test_*.py")} - {"test_contract.py"}
unaccounted = sorted(present - declared - set(hand_run) - helpers)
assert not unaccounted, f"test files neither declared nor listed as hand-run: {unaccounted}"
assert not (ROOT / "CMakeLists.txt").exists(), "MM-Air is built by airproj, not CMake"
for entry in project["targets"].get("check", []):
    assert entry["entry"] in hand_run, f"{entry['entry']} is check-only; say what it needs in tests/hand-run.txt"

for page in ("generate", "edit", "movie", "control", "prompt"):
    assert f"<property name=\"name\">{page}</property>" in ui
    assert f'"{page}"' in main

for required in (
    "MiniMax H3", "Generate H3 MP4", "Movie Maker",
    "Queue H3 take", "H3 Union ControlNet", "Stage H3 CT Request",
    "CK-INT8", "ConvRot INT8", "Donor hybrid", "24 FPS", "832×480",
    "16:9 · 1344×768", "SeedVR2 3B", "SeedVR2 7B",
    "Current Generations", "Continuity spine",
    "Prompt lab", "Qwen3-VL 4B", "Send to Generate",
    "Send to Movie Maker", "Save to History", "prompt_cancel",
    "H3 character sheet", "4 panels · faster · 3 seconds",
    "6 panels · full orbit · 5 seconds", "Anime to photoreal",
    "Character Swap", "Source Video · motion, timing, camera, staging",
    "Reference Character · identity pictures", "Build / Rebuild Prompt",
    "Open in Prompt Lab / Director", "Replace selected subject",
    "Masked Character Swap", "Preserve Outside Mask", "Preview tracked crop",
    "Localized image and video edits", "Qwen Analyze", "Build Edit Prompt",
    "Run Localized Edit", "Send to Edit", "Character Replace · no mask required",
    "Video Outpaint", "16:9 → 9:16", "9:16 → 16:9",
    "Preview Geometry", "Preview First Window", "Run Full Outpaint",
    "Exact Source", "Blended", "Window seconds", "Overlap seconds",
    "Run Qwen Director pass", "Render all shots", "Continue selected take",
    "Stitch movie", "Project bibles", "Continuity spine",
):
    assert required in ui, required

assert [item.text for item in tree.findall(".//object[@id='gen_model_list']/items/item")] == [
    "MiniMax H3 Base", "MiniMax H3 Reference", "Krea 2 Turbo", "Qwen-Image-2.1",
    "MOSS-Image Base", "MOSS-Image SFT", "Fibo 2.0", "MiniMax H3-Image", "P-H3-Image", "Ideogram 4.6"]
assert [item.text for item in tree.findall(".//object[@id='qwen_edit_model_list']/items/item")] == [
    "Qwen-Image-2.1", "Fibo 2.0 Edit Turbo", "MiniMax H3-Image", "P-H3-Image", "Fibo 2.0 Edit Turbo INT8", "Ideogram 4.6"]
assert [item.text for item in tree.findall(".//object[@id='h3_resolution_list']/items/item")] == [
    "16:9 · 1344×768", "21:9 · 1536×672", "4:3 · 1024×768",
    "1:1 · 768×768", "3:4 · 768×1024", "9:16 · 768×1344",
    "Donor · 832×480", "Custom"]
assert [item.text for item in tree.findall(".//object[@id='seedvr2_method_list']/items/item")] == [
    "SeedVR2 3B", "SeedVR2 7B", "RelayVSR 2x", "RelayVSR 4x", "H3 latent upscale",
    "Kandinsky VSR 2x", "Kandinsky VSR 4x", "Kandinsky ImageSR 2x", "Kandinsky ImageSR 4x"]
assert tree.findtext(".//object[@id='gen_seedvr2_method']/property[@name='model']") == "seedvr2_method_list"

# The selected index controls the media family and scale of an automatic restore.
kandinsky = ''.join((ROOT / "kandinsky_post.ai").read_text(encoding="utf-8").split())
for rule in (
    "first_method()->u32 effects {} { 5 }",
    "video_method(method:u32)->bool effects {} { method==5 or method==6 }",
    "image_method(method:u32)->bool effects {} { method==7 or method==8 }",
    "scale_of(method:u32)->u64 effects {} { if method==6 or method==8 {4} else {2} }",
):
    assert ''.join(rule.split()) in kandinsky, rule
assert 'kandinsky_method=if method>=kandinsky_post.first_method(){method}else{0}' in main
video_after = main.split('kandinsky_post.video_method(kandinsky_method) {', 1)[1].lstrip()
assert video_after.startswith('match generation.enable_kvsr(job,kandinsky_post.scale_of(kandinsky_method),seedvr2_seed)')
picture_after = main.split('if not finished_kandinsky and', 1)[1].split('kandinsky_picture_job=true', 1)[0]
assert 'kandinsky_post.image_method(kandinsky_method)' in picture_after
assert 'let scale=kandinsky_post.scale_of(kandinsky_method)' in picture_after
assert 'task.spawn(picture_work,fn=generation.run_kandinsky_picture)' in picture_after

# Upscale on a gallery result chooses the worker from the selected file's media type.
upscale_result = main[main.index('if id == "gen_upscale_result"'):main.index('if id == "gen_copy_downloads"')]
assert 'media.inspect(str.view(selected_result)' in upscale_result
assert 'info.kind == media.Kind.Image' in upscale_result
assert 'if kandinsky_method == 6 or kandinsky_method == 8 {4} else {2}' in upscale_result
picture, video = upscale_result.split('if picture {', 1)[1].split('} else {', 1)
assert 'scale:scale' in picture and 'scale:scale' in video
assert 'task.spawn(picture_work, fn=generation.run_kandinsky_picture)' in picture
assert 'task.spawn(video_work, fn=generation.run_kandinsky_video)' in video
assert 'krea_session.run_to_png' in generate
assert 'task.spawn(work,fn=generation.run_krea)' in main
assert 'desk.clear_video(session,"result_video")' in main
assert tree.find(".//object[@id='result_preview_overlay']//object[@id='result_video']/style/class[@name='video-fullscreen']") is not None
assert tree.find(".//object[@class='GtkOverlay']/child/object[@id='movie_monitor_video']/style/class[@name='video-fullscreen']") is not None
assert 'gen_use_image_reference' in main
assert 'array.push(prompt_pending,work)' in main
assert 'prompt_lab.cancel' in main
assert 'Cancelling Qwen; H3 remains blocked until teardown completes' in main
for widget in ("gen_character_sheet_mode", "gen_character_sheet_style",
               "gen_character_sheet_apply"):
    assert tree.find(f".//object[@id='{widget}']") is not None, widget
assert 'character_sheet.prompt' in main
assert 'character_sheet.from_video' in generate
assert '13c095e84c6d651d49ddcbdb672779cc66a7d44d' in character_sheet
assert '[2,24,45,68]' in character_sheet
assert '[2,21,42,63,84,113]' in character_sheet
assert 'let gutter: u64 = 6' in character_sheet
assert [item.text for item in tree.findall(".//object[@id='gen_mode_list']/items/item")] == [
    "Standard", "Character Swap", "Masked Character Swap"]
for widget in (
    "gen_mode", "gen_swap_fields", "gen_swap_choose_source",
    "gen_swap_source_preview", "gen_swap_source_metadata",
    "gen_swap_add_character", "gen_swap_character_refs", "gen_swap_target",
    "gen_swap_target_notes", "gen_swap_notes", "gen_swap_qwen_model",
    "gen_swap_build_prompt", "gen_swap_open_prompt", "gen_swap_clear",
    "gen_masked_fields", "gen_mask_choose", "gen_mask_preserve",
    "gen_mask_feather", "gen_mask_cleanup", "gen_mask_expand",
    "gen_mask_crop_strategy", "gen_mask_preview_crop", "gen_mask_send_edit",
):
    assert tree.find(f".//object[@id='{widget}']") is not None, widget
for widget in (
    "prompt_total_seconds", "prompt_window_seconds", "prompt_overlap_seconds",
    "prompt_build_plan", "prompt_window_report",
):
    assert tree.find(f".//object[@id='{widget}']") is not None, widget
assert 'prompt_lab.scene_instruction' in main
assert 'director.scene_plan_instruction' in prompt_lab
assert 'prompt.Task.CharacterSwap' in character_swap
assert 'prompt.attachment(source_video,prompt.AttachmentKind.Video,1)' in character_swap
assert 'prompt.AttachmentKind.Image,index+1' in character_swap
assert 'character_swap.h3_references' in main
assert 'Cancelling Qwen; H3 remains blocked until teardown completes' in main
assert 'swap_prompt_built' in main
assert 'Character Swap prompt needs all six official Ref2VA sections' in character_swap
for widget in (
    "nav_edit", "edit_choose_source", "edit_choose_mask", "edit_draw_mask",
    "edit_brush", "edit_erase_mask", "edit_clear_paint", "edit_references",
    "edit_source_picture", "edit_source_video", "edit_mask_overlay", "edit_mask_video",
    "edit_timeline", "edit_mask_visible", "edit_crop_preview", "edit_mode",
    "edit_prompt", "edit_crop_strategy", "edit_qwen_analyze",
    "edit_auto_mask_prompt", "edit_auto_mask",
    "edit_build_prompt", "edit_preview_crop", "edit_run", "edit_save_as",
    "prompt_send_edit",
    "edit_outpaint_fields", "edit_outpaint_preset", "edit_outpaint_width",
    "edit_outpaint_height", "edit_outpaint_direction", "edit_outpaint_anchor",
    "edit_outpaint_composite", "edit_outpaint_seam", "edit_outpaint_window",
    "edit_outpaint_overlap", "edit_outpaint_preview_geometry",
    "edit_outpaint_preview_window", "edit_outpaint_geometry_status",
    "edit_repair_fields", "edit_repair_start", "edit_repair_end",
    "edit_repair_handle_before", "edit_repair_handle_after",
    "edit_repair_dilation", "edit_repair_cuts", "edit_repair_memory",
    "edit_repair_window", "edit_repair_overlap", "edit_repair_preview",
    "edit_repair_report",
    "edit_motion_plan_fields", "edit_motion_heatmap", "edit_motion_add_span",
    "edit_motion_clear", "edit_motion_import", "edit_motion_export",
    "edit_timing_mode", "edit_timing_block_lo", "edit_timing_block_hi",
    "edit_timing_fade", "edit_timing_step_lo", "edit_timing_step_hi",
):
    assert tree.find(f".//object[@id='{widget}']") is not None, widget
assert [item.text for item in tree.findall(".//object[@id='edit_mode_list']/items/item")] == [
    "Image Edit", "Video Edit", "Character Replace · no mask",
    "Masked Character Replace", "Prompt-guided Local Edit", "Video Outpaint",
    "Repair Frames", "Motion Repair", "Video Swap · auto person"]
assert tree.find(".//object[@id='edit_mode']/property[@name='selected']").text == "2"
assert 'character_swap.masked_request' in main
assert 'character_swap.local_image_request' in main
assert 'character_swap.image_replace_request' in main
assert 'character_swap.edit_character_replace(edit_mode)' in main
assert 'generation_mode=if character_swap.edit_character_replace(edit_mode)' in main
assert 'character_swap.validate_local_image_prompt' in main
assert 'generation.enable_masked' in main
assert 'masked_runtime.prepare' in main
assert 'masked_runtime.finish' in generate
assert 'edit.map_to_h3' in masked_runtime
assert 'edit.composite_rgb' in masked_runtime
assert 'edit.painted' in masked_runtime
assert 'source_video:source_video' in masked_runtime
assert '"-c:v","png"' in masked_runtime
assert 'desk.seek(session,"edit_source_video"' in main
assert 'desk.mask_paint(session,"edit_canvas"' in main
assert 'task.spawn(work,fn=sam31_mask.run)' in main
assert 'automask.mask_media' in auto_mask
assert '"-vf","fps=24"' in auto_mask
assert 'the host application stayed open' in auto_mask
assert 'catch (const std::bad_alloc &)' in sam3_native
assert 'MM-Air automatic mask ready' in main
assert 'libair_sam3.so' in main
assert 'PABannier/sam3.cpp.git' in sam3_cmake
assert '01832ef85fcc8eb6488f1d01cd247f07e96ff5a9' in sam3_cmake
assert '--version-script=${AIR_SAM3_VERSION_SCRIPT}' in sam3_cmake
assert 'LINKER:-Bsymbolic' in sam3_cmake
assert re.search(r'global:\s*air_sam3_mask_media;\s*air_sam3_track_media;\s*local:\s*\*;', sam3_exports)
assert 'no full-frame fallback' in main
assert 'prompt_types.Task.Outpaint' in outpaint
assert 'outpaint.prompt_request' in main
assert 'generation.enable_repair' in main
assert 'repair_plan.build' in main
assert 'repair_runtime.finish' in generate
assert 'outside frames exact' in generate
assert 'generation.enable_timing' in main
assert 'generation.enable_outpaint' in main
assert 'outpaint_runtime.preview' in main
assert 'outpaint_runtime.stitch' in generate
assert 'masked.prepare' in outpaint_runtime
assert 'source_audio_preserved' in outpaint
assert 'decoded-tail-reference' in generate
for widget in (
    "new_project", "import_project", "export_project", "export_edit",
    "movie_shot_list", "movie_take_list", "add_shot", "duplicate_shot",
    "delete_shot", "prepare_director", "copy_request", "queue_take",
    "render_all", "continue_take", "assemble_movie", "choose_opening",
    "choose_ending", "movie_reference_list", "movie_project_list",
    "delete_project", "movie_cast_list", "movie_add_character",
    "movie_remove_character", "movie_endless_start", "movie_endless_stop",
    "movie_drift_enabled", "movie_drift_matched", "movie_drift_taper",
    "movie_drift_amount",
):
    assert tree.find(f".//object[@id='{widget}']") is not None, widget
assert 'serenity.h3.movie.v1' in movie_project
assert 'pub fn load(filename:str)' in movie_project
assert 'pub fn record_take_at' in movie_project
assert 'pub fn stitch(project:ref<Project>' in movie_project
assert 'pub fn effective_references' in movie_project
assert 'pub fn create_continuation' in movie_project
assert 'chain_link.context_for' in movie_project
assert '".airh3ctx"' in (ROOT / "h3_chain_link.ai").read_text(encoding="utf-8")
assert 'generation.enable_motion_context' in main
assert 'generation.enable_drift_control' in main
assert 'movie.record_take_at' in main
assert 'movie.stitch' in main
assert 'desk.activate(session,"queue_take")' in main
assert 'id == "prepare_director"' in main
assert 'array.push(prompt_pending,work)' in main
# Kept-loaded Qwen: requests go to one worker; every picture/video job start frees it first.
assert 'fn=prompt_lab.serve' in main and 'fn=prompt_lab.ask' in main
assert 'fn=prompt_lab.run)' not in main
# ...but a Qwen message itself must not close the kept Qwen (it would reload for every message).
for _queued in re.finditer(r'array\.push\(prompt_pending,', main):
    assert 'free_kept_qwen(' not in main[max(0, _queued.start() - 1200):_queued.start()], main[_queued.start():_queued.start() + 60]
for _spawn in re.finditer(r'array\.push\((generations|auto_mask_jobs|video_swap_jobs|people_jobs), *task\.spawn', main):
    _before = main[max(0, _spawn.start() - 1200):_spawn.start()]
    assert 'free_kept_qwen(' in _before, main[_spawn.start():_spawn.start() + 90]
for excluded in ("Klein", "Flux", "SDXL", "Z-Image", "Wan"):
    assert not re.search(rf"\b{re.escape(excluded)}\b", ui, re.IGNORECASE), excluded

for token in ("#16181b", "#1c1f23", "#23272c", "#30353b", "#e3e5e8", "#6f94c8"):
    assert token in css, token

print("MM-AIR desktop contract: native Generate/Edit/Movie workflows, unique IDs, source palette PASS")

# Prompt Lab helpers: Enter sends (Shift+Enter new line), Describe what you see, Compare my render.
assert tree.find(".//object[@id='prompt_input']/style/class[@name='send-on-enter']") is not None
for _helper in ("prompt_describe", "prompt_compare"):
    assert tree.find(f".//object[@id='{_helper}']") is not None, _helper
    assert f'id == "{_helper}"' in main, _helper
assert 'enter_sends' in main and 'string.copy("prompt_run")' in main
print("MM-AIR Prompt Lab Enter/Describe/Compare contract PASS")
