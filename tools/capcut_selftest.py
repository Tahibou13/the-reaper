"""CapCut project export self-test (studio/capcut.py). Nothing is ever written into CapCut's own projects folder: every check runs on a
SYNTHETIC CapCut projects folder (a temp folder, YTA_CAPCUT_DRAFTS) holding a member's own project in CapCut 9.6's plain-JSON layout -
with every field studio/capcut.py and Papa Tahibou TALL's make_capcut.py read or write: tracks / segments / materials / extra_material_refs / source
and target ranges / common_keyframes / clip, draft_meta_info.json with its media panel, Timelines/project.json + the per-timeline copy,
the six side files, root_meta_info.json - plus an older one-track layout, an encrypted project, a project without audio and one this
studio made. When CapCut is on the PC, its real projects are used as templates too: copied (project files only) into a temp folder,
and CapCut's folder is checked unchanged. Nothing is rendered; the real projects in projects/ are only read (their kits go to
projects/<slug>/out/capcut/ and are deleted at the end).

  .venv\\Scripts\\python.exe tools\\capcut_selftest.py            -> "ALL OK (N checks)" or the first failed check
  .venv\\Scripts\\python.exe tools\\capcut_selftest.py <slug> ... only these projects;  CC_ALL=1 report every failed check;  CC_KEEP=1 keep

Per video (every engine found in projects/): the project folder lands in the projects folder under its name and nothing else changes
(the template is byte for byte untouched, no temp folder left), draft_content.json = the Timelines copy, project.json points at it,
timeline_layout.json names the new timeline, every id is unique, every segment's material and extra_material_refs exist, nothing of
the template's look is copied (transitions, animations, effects, crop, scale / rotation / flip), the canvas / fps are the video's, V1
runs from 0 to the end without a hole or an overlap, every source range sits inside its media, every video clip is muted, every
material path is a file inside the kit and never from a reference / private folder; against the Premiere export of the same video:
the same V1 cuts and every audio clip at the same time and level (muted where Premiere switches it off), the camera (frames of the
finished video vs V1 drawn the way CapCut places a clip: scale relative to the fitted clip, position in half-canvas units); the media
panel (draft_meta_info.json) lists every file + the finished video with the materials' ids, the project list (root_meta_info.json) has
the new entry on top with draft_ids + 1 and a backup of the old list; the kit's READ_ME / CREDITS / captions / markers / kit.json.
Then: a 2nd click = the same project, --again = "<title> 2", an explicit name that is taken, CapCut running (before and at the last
moment), only an encrypted project, no project, --template, a failed list update (nothing left behind), drafts_root per system, the
page's routes, free_space.py on kits, What's new / CLAUDE.md / the page button. Since the review of 2026-10-26: the template's first
clip and song carry the member's own processing (a grade, chroma key, rounded corners, background blur, Remove background, Stabilize,
Enhance, Retouch, Isolate voice, loudness, noise reduction, enterprise / AI-shorts flags) and none of it may reach the project; CapCut's
own Draft location (globalSetting) is where the project goes; 78-95 character titles made three times; a fade's 'off' a fraction of a
frame past its clip's snapped end, and every Premiere fade to silence ending at 0 in CapCut; louder copies of .mp3 / .m4a sound as
.wav; a newest encrypted project refuses (an older plain one is never used), a half-saved one does not; a kit file rewritten since
(through its hard link) = a new project with a note; free_space keeps kits made for a projects folder CapCut no longer uses.
CapCut for Mac (2026-10-26, a member's "make a project first" on CapCut 9.5 for Mac): the same member's project as CapCut for Mac saves
it (draft_info.json only, POSIX paths, its list entry -> draft_info.json; built from the synthetic 9.6 one: no third-party file is
copied) is the template; the project is written as draft_info.json (+ Timelines/<id>/), clip for clip, keyframe for keyframe, volume
for volume the Windows export of the same video; its list entry points at draft_info.json; no backslash; another copy, a taken name, an
encrypted (base64) draft_info.json, CapCut running (Mac words: quit it, Cmd+Q), a template with BOTH files, CapCut for Mac 9.2.8's newer
per-timeline copy, an empty media panel; the Mac folders (~/Movies, the App Store container), the App Store build whose files spell
its folder through its container (a linked container - a junction on Windows: the new project spelled the same way, its entry copied
from the template's, the container never read), the Mac running check (pgrep / ps
answers simulated), free_space on renamed Mac projects. $YTA_CAPCUT_SYSTEM=Darwin makes the module act as a Mac.
Fast export to CapCut (2026-10-27, fast_checks): a synthetic Fast export model with NO finished video goes through export_model - V1-V4
named for CapCut, the light leak with CapCut's Screen blend (mix_mode 871339 / 6758325170760323597, the entry CapCut 9.6 keeps when it
saves) and its fade as Opacity keyframes, a ProRes 4444 piece + still pictures, the mastered mix on and the stem muted, every file in
the kit, no finished video in the media panel, a cover from V1, kit.json kind fast, READ_ME (Export, already mastered), "<title> (fast)
2" the 2nd time, CapCut open / not found refused before anything is written.
CapCut for Mac only reads its own folders (2026-11-08, a member's Fast export with the studio in ~/Documents: every clip "File not
accessible"; fast_mac_checks, mac_checks, mac_container_check - the quick offline version is tools/capcut_red_selftest.py): as a Mac
every clip / sound / media panel path is the project's OWN copy (<project>/Resources/yta_kit, spelled as CapCut spells its folder, each
file there), a Mac project made before that is never "already in CapCut", too little disk for real copies is refused. main() pins the
kit layout ($YTA_CAPCUT_INSIDE=0) for every other check, so they pass on a real Mac too."""
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import base64, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time, uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from studio import capcut as CC                      # noqa: E402
from studio import premiere as PR                    # noqa: E402

DEFAULT = ["test-45s-v2-786a", "shorts_demo_fact", "shorts_t_topn", "incredible-animal-rescues-6ae1_1",
           "threed_r5_showcase", "stick_long_demo_cozy", "why-most-people-never-save-m-e6b6_1", "facecam_demo", "hcprev_gadzhi",
           "Papa Tahibou TALL_bex:clipper4_1", "dbcooper_1971", "doc3d_clone_morris"]
N, FAILED = [0], []
REAL_RUNNING = CC.capcut_running                    # main() swaps it for "not running"; the Mac check is tested on the real one
KEEP_GOING = os.environ.get("CC_ALL") == "1"
US = CC.US


def ok(cond, what):
    N[0] += 1
    if not cond:
        if KEEP_GOING:
            FAILED.append(what); print(f"  FAIL {what}"); return False
        raise SystemExit(f"FAILED: {what}")
    print(f"  ok  {what}")
    return True


def U():
    return str(uuid.uuid4()).upper()


def _ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


# ------------------------------------------------------------------ a synthetic CapCut 9.x projects folder
def make_member_project(root, folder, name, kind="ok", mtime=None):
    """a member's own CapCut project in CapCut 9.6's layout (read from real 9.6.0 projects: an empty main video track, the clip on a
    flag-2 track, speed / placeholder / canvas / sound-channel / colour / vocal-separation materials on a clip, beats on a song, a
    music_id on a local song, the timeline named in the member's language). kind ok (a clip + a song, with a look on the clip: zoom,
    rotation, flip, crop, a transition, an in-animation, an effect, a fade + beat marks on the song), ok_flat (an older layout: one
    flag-0 video track), locked (draft_content.json encrypted), noaudio (a clip only)"""
    d = os.path.join(root, folder)
    os.makedirs(d)
    cid, now = U(), int(time.time() * US)
    clip = "C:/Users/member/Videos/holiday clip.mp4"
    song = "C:/Users/member/Music/song.mp3"
    m = lambda kind, **kw: dict(id=U(), **kw)
    speed_v, speed_a = m("s", curve_speed=None, mode=0, speed=1.0, type="speed"), m("s", curve_speed=None, mode=0, speed=1.0, type="speed")
    canvas = m("c", album_image="", blur=0.0, color="", image="", image_id="", image_name="", source_platform=0, team_id="", type="canvas_color")
    scm_v, scm_a = (m("m", audio_channel_mapping=0, is_config_open=False, type="") for _ in range(2))
    vs_v, vs_a = (m("v", choice=0, production_path="", removed_sounds=[], time_range=None, type="vocal_separation") for _ in range(2))
    trans = m("t", category_id="", category_name="", duration=466666, effect_id="322577", is_overlap=True, name="Mix", path="", platform="all",
              request_id="", resource_id="6724239785549029901", type="transition")
    anim = m("a", animations=[{"anim_adjust_params": None, "category_id": "in", "category_name": "In", "duration": 500000, "id": "431662",
                               "material_type": "video", "name": "Zoom in", "panel": "video", "path": "", "platform": "all", "request_id": "",
                               "resource_id": "6798320778182922760", "start": 0, "type": "in"}], multi_language_current="none", type="sticker_animation")
    vfx = m("e", adjust_params=[], apply_target_type=0, category_id="", category_name="", effect_id="1234", name="Shake", path="", platform="all",
            render_index=11000, type="video_effect", value=1.0)
    afade = m("f", fade_in_duration=1000000, fade_out_duration=0, fade_type=0, type="audio_fade")
    afx = m("x", audio_adjust_params=[], category_id="", category_name="", name="Echo", path="", platform="all", resource_id="7", type="audio_effect")
    beats = m("b", type="beats", enable_ai_beats=True, gear=404, gear_count=0, mode=404, user_beats=[1000000, 2500000], user_delete_ai_beats=None,
              ai_beats={"melody_url": "https://x/m", "melody_path": "C:/m.json", "beats_url": "", "beats_path": "C:/b.json", "melody_percents": [0.3],
                        "beat_speed_infos": [{"x": 1}]})
    ph_v, ph_a = (m("p", type="placeholder_info", meta_type="none", res_path="", res_text="", error_path="", error_text="") for _ in range(2))
    mcol = m("c", is_color_clip=False, is_gradient=False, solid_color="", gradient_colors=[], gradient_percents=[], gradient_angle=90.0, width=0.0, height=0.0)
    vmat = m("vm", aigc_type="none", audio_fade=None, cartoon_path="", category_id="", category_name="local", check_flag=63487,
             crop={"lower_left_x": 0.1, "lower_left_y": 0.9, "lower_right_x": 0.9, "lower_right_y": 0.9, "upper_left_x": 0.1, "upper_left_y": 0.1,
                   "upper_right_x": 0.9, "upper_right_y": 0.1}, crop_ratio="free", crop_scale=1.25, duration=12000000, extra_type_option=0,
             formula_id="", freeze=None, has_audio=True, height=1080, intensifies_audio_path="", intensifies_path="", is_ai_generate_content=False,
             is_copyright=False, is_text_edit_overdub=False, is_unified_beauty_mode=False, local_id="", local_material_id="0b1c2d3e-aaaa-bbbb-cccc-000000000001",
             material_id="", material_name="holiday clip.mp4", material_url="", matting={"flag": 0, "has_use_quick_brush": False, "interactiveTime": [],
             "path": "", "strokes": []}, media_path="", object_locked=None, origin_material_id="", path=clip, picture_from="none",
             picture_set_category_id="", picture_set_category_name="", request_id="", reverse_intensifies_path="", reverse_path="", smart_motion=None,
             source=0, source_platform=0, stable={"matrix_path": "", "stable_level": 0, "time_range": {"duration": 0, "start": 0}}, team_id="",
             type="video", video_algorithm={"algorithms": [], "path": "", "time_range": None}, width=1920)
    amat = m("am", app_id=0, category_id="", category_name="local", check_flag=1, copyright_limit_type="none", duration=180000000, effect_id="",
             formula_id="", intensifies_path="", is_ai_clone_tone=False, is_text_edit_overdub=False, is_ugc=False, local_material_id="0b1c2d3e-aaaa-bbbb-cccc-000000000002",
             music_id="9f250ad7-7b33-4ee7-b115-9c5c023e953a", name="song.mp3", path=song, query="", request_id="", resource_id="", search_id="", source_from="", source_platform=0,
             team_id="", text_id="", tone_category_id="", tone_category_name="", tone_effect_id="", tone_effect_name="", tone_platform="",
             tone_second_category_id="", tone_second_category_name="", tone_speaker="", tone_type="", type="extract_music", video_id="", wave_points=[])
    kf = {"id": U(), "keyframe_list": [{"curveType": "Line", "graphID": "", "left_control": {"x": 0.0, "y": 0.0}, "id": U(),
                                        "right_control": {"x": 0.0, "y": 0.0}, "string_value": "", "time_offset": 0, "values": [1.3]},
                                       {"curveType": "Line", "graphID": "", "left_control": {"x": 0.0, "y": 0.0}, "id": U(),
                                        "right_control": {"x": 0.0, "y": 0.0}, "string_value": "", "time_offset": 2000000, "values": [1.6]}],
          "material_id": "", "property_type": "KFTypeScaleX"}
    seg_common = dict(caption_info=None, cartoon=False, desc="", digital_human_template_group_id="", enable_adjust=True,
                      enable_adjust_mask=False, enable_color_correct_adjust=False, enable_color_curves=True, enable_color_match_adjust=False,
                      enable_color_wheels=True, enable_hsl=False, enable_lut=True, enable_smart_color_adjust=False, enable_video_mask=True,
                      group_id="", hdr_settings={"intensity": 1.0, "mode": 1, "nits": 1000}, intensifies_audio=False, is_loop=False,
                      is_placeholder=False, is_tone_modify=False, keyframe_refs=[], lyric_keyframes=None, raw_segment_id="",
                      responsive_layout={"enable": False, "horizontal_pos_layout": 0, "size_layout": 0, "target_follow": "", "vertical_pos_layout": 0},
                      reverse=False, speed=1.0, template_id="", template_scene="default", track_attribute=0, track_render_index=0,
                      uniform_scale={"on": True, "value": 1.0}, visible=True)
    vseg = dict(seg_common, id=U(), material_id=vmat["id"], render_index=1, volume=1.0, last_nonzero_volume=1.0,
                clip={"alpha": 0.8, "flip": {"horizontal": True, "vertical": False}, "rotation": 15.0, "scale": {"x": 1.3, "y": 1.3},
                      "transform": {"x": 0.2, "y": -0.1}},
                common_keyframes=[kf], extra_material_refs=[speed_v["id"], ph_v["id"], canvas["id"], scm_v["id"], mcol["id"], trans["id"], anim["id"],
                                                            vfx["id"], vs_v["id"]],
                source_timerange={"duration": 8000000, "start": 2000000}, target_timerange={"duration": 8000000, "start": 0})
    aseg = dict(seg_common, id=U(), material_id=amat["id"], render_index=0, volume=0.5, last_nonzero_volume=0.5, clip=None, common_keyframes=[],
                extra_material_refs=[speed_a["id"], ph_a["id"], beats["id"], scm_a["id"], afade["id"], afx["id"], vs_a["id"]],
                source_timerange={"duration": 8000000, "start": 0}, target_timerange={"duration": 8000000, "start": 0})
    mats = {k: [] for k in ("audio_balances", "audio_effects", "audio_fades", "audios", "beats", "canvases", "chromas", "color_curves",
                            "digital_humans", "drafts", "effects", "flowers", "green_screens", "handwrites", "hsl", "images", "log_color_wheels",
                            "loudnesses", "manual_deformations", "masks", "material_animations", "material_colors", "multi_language_refs",
                            "placeholders", "plugin_effects", "primary_color_wheels", "realtime_denoises", "shapes", "smart_crops",
                            "smart_relights", "sound_channel_mappings", "speeds", "stickers", "tail_leaders", "text_templates", "texts",
                            "time_marks", "transitions", "video_effects", "video_trackings", "videos", "vocal_beautifys", "vocal_separations")}
    mats.update(videos=[vmat], audios=[amat], speeds=[speed_v, speed_a], canvases=[canvas], sound_channel_mappings=[scm_v, scm_a],
                vocal_separations=[vs_v, vs_a], transitions=[trans], material_animations=[anim], video_effects=[vfx], audio_fades=[afade],
                audio_effects=[afx], beats=[beats], placeholder_infos=[ph_v, ph_a], material_colors=[mcol])
    if kind == "ok":                     # the member's newest clip carries THEIR processing (none of it may reach our clips): a grade,
        for kn, x in (("hsl", dict(type="hsl", hue=0.3, saturation=0.5)),          # chroma key, corners, shadow, relight, retouch on the
                      ("primary_color_wheels", dict(type="primary_color_wheel", lift=[0.1, 0.0, 0.0])),        # clip; loudness + noise
                      ("color_curves", dict(type="color_curve", points=[[0, 0], [0.5, 0.7]])),                 # on the song (CapCut
                      ("green_screens", dict(type="green_screen", color="#00FF00", intensity=0.6)),            # 9.6's material kinds)
                      ("video_radius", dict(type="video_radius", radius=0.4)), ("video_shadows", dict(type="video_shadow", alpha=0.8)),
                      ("smart_relights", dict(type="smart_relight", intensity=0.7)), ("manual_beautys", dict(type="manual_beauty", value=0.5))):
            y = dict(id=U(), **x); mats.setdefault(kn, []).append(y); vseg["extra_material_refs"].append(y["id"])
        for kn, x in (("loudnesses", dict(type="loudness", enable=True, target_loudness=-14.0, file_path="C:/x/loud/song_norm.wav")),
                      ("realtime_denoises", dict(type="realtime_denoise", enable=True, denoise_mode=2))):
            y = dict(id=U(), **x); mats.setdefault(kn, []).append(y); aseg["extra_material_refs"].append(y["id"])
        canvas.update(type="canvas_blur", blur=0.375, image="C:/x/canvas/blur.png")                   # background blur
        vs_a.update(choice=1, production_path="C:/x/vocal/song_vocals.wav", removed_sounds=["bgm"])     # Isolate voice on the song
        vmat.update(matting=dict(vmat["matting"], flag=1, path="C:/x/matting/mask.png", mask_video_path="C:/x/matting/mask.mp4"),
                    stable={"matrix_path": "C:/x/stable/matrix.dat", "stable_level": 2, "time_range": {"duration": 8000000, "start": 0}},
                    video_algorithm={"algorithms": ["quality_enhance"], "path": "C:/x/enhance/clip_hd.mp4", "time_range": {"duration": 8000000, "start": 0},
                                     "quality_enhance": {"path": "C:/x/enhance/q.mp4", "level": 2}},
                    corner_pin={"upper_left": [0.1, 0.1]}, surface_trackings=[{"id": "t1", "path": "C:/x/track.json"}],
                    beauty_face_auto_preset={"preset_id": "77", "name": "Natural", "rate_map": "x", "scene": "y"},
                    video_mask_stroke={"resource_id": "9", "path": "C:/x/stroke.png", "type": "solid", "color": "#fff", "size": 5.0, "alpha": 1.0})
        vseg.update(desc="my holiday clip", enable_hsl=True)
    flat = kind == "ok_flat"
    tracks = ([] if flat else [{"attribute": 0, "flag": 0, "id": U(), "is_default_name": True, "name": "", "segments": [], "type": "video"}])
    tracks.append({"attribute": 0, "flag": 0 if flat else 2, "id": U(), "is_default_name": True, "name": "", "segments": [vseg], "type": "video"})
    vseg["track_render_index"] = len(tracks) - 1
    if flat:
        vseg["render_index"] = 0
    if kind != "noaudio":
        tracks.append({"attribute": 1, "flag": 0, "id": U(), "is_default_name": True, "name": "", "segments": [aseg], "type": "audio"})
        aseg["track_render_index"] = len(tracks) - 1
    content = {"canvas_config": {"background": None, "height": 1080, "ratio": "original", "width": 1920}, "color_space": 0,
               "config": {"adjust_max_index": 1, "attachment_info": [], "combination_max_index": 1, "export_range": None, "extract_audio_last_index": 1,
                          "lyrics_recognition_id": "", "lyrics_sync": True, "lyrics_taskinfo": [], "maintrack_adsorb": True, "material_save_mode": 0,
                          "original_sound_last_index": 1, "record_audio_last_index": 1, "sticker_max_index": 1, "subtitle_recognition_id": "X1",
                          "subtitle_sync": True, "subtitle_taskinfo": [{"id": "old"}], "system_font_list": [], "video_mute": False, "zoom_info_params": None},
               "cover": None, "create_time": 0, "duration": 8000000, "extra_info": None, "fps": 30.0, "free_render_index_mode_on": False,
               "group_container": None, "id": cid, "keyframe_graph_list": [],
               "keyframes": {"adjusts": [], "audios": [], "effects": [], "filters": [], "handwrites": [], "stickers": [], "texts": [], "videos": []},
               "last_modified_platform": {"app_id": 359289, "app_source": "cc", "app_version": "9.6.0", "os": "windows", "os_version": "10.0.22631"},
               "materials": mats, "mutable_config": None, "name": "", "new_version": "121.0.0",
               "platform": {"app_id": 359289, "app_source": "cc", "app_version": "9.6.0", "os": "windows", "os_version": "10.0.22631"},
               "relationships": [], "render_index_track_mode_on": True, "retouch_cover": None, "source": "default", "static_cover_image_path": "",
               "time_marks": None, "tracks": tracks, "update_time": 0, "version": 360000,
               "function_assistant_info": {"normalize_loudness": kind == "ok", "normalize_loudness_segid_list": [aseg["id"]] if kind == "ok" else [],
                                           "retouch": False, "retouch_segid_list": [], "auto_adjust_fixed_value": 50.0, "fps": {"num": 0, "den": 1}}}
    js = json.dumps(content, ensure_ascii=False, separators=(",", ":"))
    if kind == "locked":
        open(os.path.join(d, "draft_content.json"), "wb").write(os.urandom(4096))
    else:
        open(os.path.join(d, "draft_content.json"), "w", encoding="utf-8").write(js)
    rootfs = root.replace("/", "\\")
    ent = {"create_time": now // US, "duration": 12000000, "extra_info": "holiday clip.mp4", "file_Path": clip, "height": 1080,
           "id": "0b1c2d3e-aaaa-bbbb-cccc-000000000001", "import_time": now // US, "import_time_ms": now, "item_source": 1, "md5": "",
           "metetype": "video", "roughcut_time_range": {"duration": -1, "start": -1}, "sub_time_range": {"duration": -1, "start": -1},
           "type": 0, "width": 1920}
    meta = {"cloud_package_completed_time": "", "draft_cloud_capcut_purchase_info": "", "draft_cloud_last_action_download": False,
            "draft_cloud_materials": [], "draft_cloud_purchase_info": "", "draft_cloud_template_id": "", "draft_cloud_tutorial_info": "",
            "draft_cloud_videocut_purchase_info": "", "draft_cover": "draft_cover.jpg", "draft_deeplink_url": "",
            "draft_enterprise_info": ({"draft_enterprise_extra": "x", "draft_enterprise_id": "ent-1", "draft_enterprise_name": "Acme team",
                                       "enterprise_material": [{"id": "m1"}]} if kind == "ok" else
                                      {"draft_enterprise_extra": "", "draft_enterprise_id": "", "draft_enterprise_name": "", "enterprise_material": []}),
            "draft_fold_path": d.replace("\\", "/"), "draft_id": U(), "draft_is_ai_packaging_used": False, "draft_is_ai_shorts": kind == "ok",
            "draft_is_ai_translate": False, "draft_is_article_video_draft": False, "draft_is_from_deeplink": "false", "draft_is_invisible": False,
            "draft_materials": [{"type": 0, "value": [ent]}, {"type": 1, "value": []}, {"type": 2, "value": []}, {"type": 3, "value": []},
                                {"type": 6, "value": []}, {"type": 7, "value": []}, {"type": 8, "value": []}],
            "draft_materials_copied_info": [], "draft_name": name, "draft_new_version": "", "draft_removable_storage_device": "",
            "draft_root_path": rootfs, "draft_segment_extra_info": [], "draft_timeline_materials_size_": 123456, "draft_type": "",
            "tm_draft_cloud_completed": "", "tm_draft_cloud_modified": 0, "tm_draft_create": now, "tm_draft_modified": now, "tm_draft_removed": 0,
            "tm_duration": 8000000}
    open(os.path.join(d, "draft_meta_info.json"), "w", encoding="utf-8").write(json.dumps(meta, ensure_ascii=False, separators=(",", ":")))
    os.makedirs(os.path.join(d, "Timelines", cid))
    if kind != "locked":
        open(os.path.join(d, "Timelines", cid, "draft_content.json"), "w", encoding="utf-8").write(js)
    pj = {"config": {"color_space": -1, "render_index_track_mode_on": False, "use_float_render": False}, "create_time": now, "id": U(),
          "main_timeline_id": cid, "timelines": [{"create_time": now, "id": cid, "is_marked_delete": False, "name": "Chronologie 01", "update_time": now}],
          "update_time": now, "version": 0}
    open(os.path.join(d, "Timelines", "project.json"), "w", encoding="utf-8").write(json.dumps(pj, separators=(",", ":")))
    open(os.path.join(d, "draft_settings"), "w", encoding="utf-8").write(f"[General]\ndraft_create_time={now // US}\ndraft_last_edit_time={now // US}\n"
                                                                        "real_edit_keys=1\nreal_edit_seconds=12\n")
    for f, obj in (("draft_agency_config.json", {"is_auto_agency_enabled": False, "is_auto_agency_popup": False, "is_single_agency_mode": False,
                                                 "marterials": None, "use_converter": False, "video_resolution": 720}),
                   ("draft_biz_config.json", {}), ("attachment_pc_common.json", {"ai_packaging_infos": [], "ai_packaging_report_info": {}}),
                   ("timeline_layout.json", {"dockItems": [{"dockIndex": 0, "ratio": 1, "timelineIds": [cid], "timelineNames": ["Chronologie 01"]}],
                                             "layoutOrientation": 1}),
                   ("performance_opt_info.json", {"manual_cancle_precombine_segs": None})):
        open(os.path.join(d, f), "w", encoding="utf-8").write(json.dumps(obj, separators=(",", ":")))
    _ff("-f", "lavfi", "-i", "color=c=0x334455:s=320x180", "-frames:v", "1", os.path.join(d, "draft_cover.jpg"))
    if mtime:
        for dp, _, fs in os.walk(d):
            for f in fs:
                os.utime(os.path.join(dp, f), (mtime, mtime))
    return d, {"cover": d.replace("\\", "/") + "/draft_cover.jpg", "draft_fold_path": d.replace("\\", "/"), "draft_id": meta["draft_id"],
               "draft_json_file": d.replace("\\", "/") + "/draft_content.json", "draft_name": name, "draft_root_path": rootfs}


def root_entry(info, **kw):
    e = {"cloud_package_completed_time": "", "draft_cloud_capcut_purchase_info": "", "draft_cloud_last_action_download": False,
         "draft_cloud_materials": [], "draft_cloud_purchase_info": "", "draft_cloud_template_id": "", "draft_cloud_tutorial_info": "",
         "draft_cloud_videocut_purchase_info": "", "draft_cover": info["cover"], "draft_fold_path": info["draft_fold_path"],
         "draft_id": info["draft_id"], "draft_is_ai_shorts": False, "draft_is_cloud_temp_draft": False, "draft_is_invisible": False,
         "draft_is_web_article_video": False, "draft_json_file": info["draft_json_file"], "draft_name": info["draft_name"], "draft_new_version": "",
         "draft_root_path": info["draft_root_path"], "draft_timeline_materials_size": 123456, "draft_type": "", "draft_web_article_video_enter_from": "",
         "streaming_edit_draft_ready": True, "tm_draft_cloud_completed": "", "tm_draft_cloud_entry_id": -1, "tm_draft_cloud_modified": 0,
         "tm_draft_cloud_parent_entry_id": -1, "tm_draft_cloud_space_id": -1, "tm_draft_cloud_user_id": -1, "tm_draft_create": 1, "tm_draft_modified": 1,
         "tm_draft_removed": 0, "tm_duration": 8000000}
    e.update(kw)
    return e


def make_drafts(base, kinds=(("0512", "Older layout", "ok_flat"), ("0717", "My holiday edit", "ok"), ("1003", "Locked newer", "locked"),
                             ("0901", "Clip only", "noaudio"))):
    root = os.path.join(base, "com.lveditor.draft")
    os.makedirs(root)
    ents, t = [], time.time() - 3 * 86400
    for k, (folder, name, kind) in enumerate(kinds):
        _, info = make_member_project(root, folder, name, kind, mtime=t + k * 3600)      # the locked one is the NEWEST
        ents.append(root_entry(info, tm_draft_cloud_entry_id=7 if kind == "ok" else -1, draft_is_ai_shorts=kind == "ok",
                               draft_type="ai_shorts" if kind == "ok" else ""))
    ents.reverse()                                                                       # newest on top, as CapCut lists them
    json.dump({"all_draft_store": ents, "draft_ids": len(ents), "root_path": root.replace("/", "\\")},
              open(os.path.join(root, "root_meta_info.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return root


# ------------------------------------------------------------------ the same member's project as CapCut 9.5 for MAC saves it
MAC_CLIP = "/Users/member/Movies/holiday clip.mov"
MAC_SONG = "/Users/member/Library/Containers/com.lemon.lvoverseas/Data/Movies/CapCut/User Data/Cache/music/song.mp3"
MAC_PLATFORM = {"os": "mac", "os_version": "15.5", "app_id": 359289, "app_version": "9.5.0", "app_source": "cc", "device_id": "",
                "hard_disk_id": "", "mac_address": ""}


def _mac_text(js):
    """a synthetic Windows project file's JSON -> CapCut 9.5 for Mac's: absolute POSIX paths (the clip in ~/Movies, a CapCut library
    song in the App Store container's cache, the member's processed files), platform mac / 9.5.0 / format 187.0.0 (the fields a CapCut
    9.5 for Mac draft_info.json carries, read on a published Mac sample: same keys as 9.6 for Windows)"""
    js = (js.replace("C:/Users/member/Videos/holiday clip.mp4", MAC_CLIP).replace("C:/Users/member/Music/song.mp3", MAC_SONG)
          .replace("C:/", "/Users/member/"))
    j = json.loads(js)
    for k in ("platform", "last_modified_platform"):
        if isinstance(j.get(k), dict):
            j[k] = dict(MAC_PLATFORM)
    if "new_version" in j:
        j["new_version"] = "187.0.0"
    return json.dumps(j, ensure_ascii=False, separators=(",", ":"))


def macify(d, root, files=("draft_info.json",), kind="ok"):
    """a project of make_member_project -> CapCut for Mac's layout: the timeline as draft_info.json (no draft_content.json - newer Mac
    builds; `files` = both for a project that has both), the per-timeline copy under the same name(s), POSIX paths with forward slashes
    in draft_meta_info.json (draft_fold_path / draft_root_path / file_Path); kind locked = base64 text + crypto_key_store.dat (how
    encrypted Mac drafts look). Returns the root_meta_info entry's info."""
    cj = os.path.join(d, "draft_content.json")
    cid = json.load(open(os.path.join(d, "Timelines", "project.json"), encoding="utf-8"))["main_timeline_id"]
    tl = os.path.join(d, "Timelines", cid)
    if kind == "locked":
        os.remove(cj)
        open(os.path.join(d, "draft_info.json"), "w", encoding="ascii").write(base64.b64encode(os.urandom(3000)).decode())
        open(os.path.join(d, "crypto_key_store.dat"), "wb").write(os.urandom(64))
    else:
        js = _mac_text(open(cj, encoding="utf-8").read())
        os.remove(cj)
        os.remove(os.path.join(tl, "draft_content.json"))
        for f in files:
            open(os.path.join(d, f), "w", encoding="utf-8").write(js)
            open(os.path.join(tl, f), "w", encoding="utf-8").write(js)
    mp = os.path.join(d, "draft_meta_info.json")
    meta = json.loads(_mac_text(open(mp, encoding="utf-8").read()))
    meta.update(draft_fold_path=CC.fw(d), draft_root_path=CC.fw(root))
    open(mp, "w", encoding="utf-8").write(json.dumps(meta, ensure_ascii=False, separators=(",", ":")))
    jf = "draft_info.json" if "draft_info.json" in files or kind == "locked" else files[0]
    return {"cover": CC.fw(d) + "/draft_cover.jpg", "draft_fold_path": CC.fw(d), "draft_id": meta["draft_id"],
            "draft_json_file": CC.fw(d) + "/" + jf, "draft_name": meta["draft_name"], "draft_root_path": CC.fw(root)}


def _touch(d, t):
    for dp, _, fs in os.walk(d):
        for f in fs:
            os.utime(os.path.join(dp, f), (t, t))


def make_mac_drafts(base, kinds=(("0512", "Older layout", "ok_flat"), ("0717", "My Mac edit", "ok"), ("1003", "Locked newer", "locked"),
                                 ("0901", "Clip only", "noaudio"))):
    """CapCut 9.5 for Mac's projects folder (~/Movies/CapCut/User Data/Projects/com.lveditor.draft): every project draft_info.json-only
    (or the files a kind's 4th item names), the project list with POSIX-style paths and draft_json_file -> .../draft_info.json"""
    root = os.path.join(base, "com.lveditor.draft")
    os.makedirs(root)
    ents, t = [], time.time() - 3 * 86400
    for k, (folder, name, kind, *files) in enumerate(kinds):
        d, _ = make_member_project(root, folder, name, kind)
        info = macify(d, root, files[0] if files else ("draft_info.json",), kind)
        _touch(d, t + k * 3600)
        ents.append(root_entry(info))
    ents.reverse()
    json.dump({"all_draft_store": ents, "draft_ids": len(ents), "root_path": CC.fw(root)},
              open(os.path.join(root, "root_meta_info.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return root


def tree_hash(d):
    h = hashlib.sha1()
    for dp, dn, fs in os.walk(d):
        dn.sort()
        for f in sorted(fs):
            p = os.path.join(dp, f)
            h.update(os.path.relpath(p, d).encode()); h.update(open(p, "rb").read())
    return h.hexdigest()


def Papa Tahibou TALL_reads(folder):
    """what Papa Tahibou TALL's make_capcut.py reads of a template, on any project folder: plain JSON, a video and an audio track with segments,
    every segment's material + refs by id, the meta's media panel entry - True when his script could take it as its template"""
    s = json.load(open(os.path.join(folder, "draft_content.json"), encoding="utf-8"))
    if not (any(t["type"] == "video" and t["segments"] for t in s.get("tracks", [])) and any(t["type"] == "audio" and t["segments"] for t in s.get("tracks", []))):
        return False
    by_id = {x["id"]: (k, x) for k, lst in s["materials"].items() if isinstance(lst, list) for x in lst if isinstance(x, dict) and "id" in x}
    vtr = [t for t in s["tracks"] if t["type"] == "video" and t["segments"]][0]
    atr = [t for t in s["tracks"] if t["type"] == "audio" and t["segments"]][0]
    meta = json.load(open(os.path.join(folder, "draft_meta_info.json"), encoding="utf-8"))
    ent = next((g["value"][0] for g in meta.get("draft_materials", []) if g.get("value")), None)
    return (vtr["segments"][0]["material_id"] in by_id and atr["segments"][0]["material_id"] in by_id and ent is not None
            and all(r in by_id for t in s["tracks"] for g in t["segments"] for r in g.get("extra_material_refs", [])))


# ------------------------------------------------------------------ the strict check of one made project
def _all_ids(d):
    out = []
    for t in d["tracks"]:
        out.append(t["id"])
        for s in t["segments"]:
            out.append(s["id"])
            for kl in s.get("common_keyframes") or []:
                out.append(kl["id"]); out += [k["id"] for k in kl["keyframe_list"]]
    for k, lst in d["materials"].items():
        if isinstance(lst, list):
            out += [x["id"] for x in lst if isinstance(x, dict) and "id" in x]
    return out


def v1_of(d):
    return next(t for t in d["tracks"] if t["type"] == "video" and t["name"] == "V1 Footage")["segments"]


def _at_kf(seg, prop, static, t_off):
    kl = next((k for k in seg.get("common_keyframes") or [] if k["property_type"] == prop), None)
    if not kl:
        return static
    ks = [(k["time_offset"], k["values"][0]) for k in kl["keyframe_list"]]
    if t_off <= ks[0][0]:
        return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if a <= t_off <= b:
            return va + (vb - va) * ((t_off - a) / (b - a) if b > a else 1.0)
    return ks[-1][1]


def check_project(man, label, target, root, store_before, tpl_hash, tpl_folder):
    job = PR.Job(target)
    folder, kit = man["draft_folder"], man["kit"]
    ok(os.path.isdir(folder) and os.path.basename(folder) == CC.folder_name(man["name"]),
       f'{label}: the project folder is in CapCut\'s projects folder under its name ("{man["name"]}")')
    ok(not [e for e in os.listdir(root) if e.startswith(CC.TMP)], f"{label}: no temp folder left in CapCut's projects folder")
    ok(tree_hash(tpl_folder) == tpl_hash, f"{label}: the template project is untouched (every file byte for byte)")
    raw = open(os.path.join(folder, "draft_content.json"), encoding="utf-8").read()
    d = json.loads(raw)
    ok("\n" not in raw and ", " not in raw[:2000], f"{label}: draft_content.json is compact JSON ({len(raw) / 1024:.0f} KB)")
    info = PR.probe(job.video)
    W, H = info["v"]["w"], info["v"]["h"]
    fps = CC._fps_of(info)
    ok(d["canvas_config"]["width"] == W and d["canvas_config"]["height"] == H and d["fps"] == float(fps),
       f"{label}: canvas {W}x{H} at {fps} fps (the video's own)")
    pj = json.load(open(os.path.join(folder, "Timelines", "project.json"), encoding="utf-8"))
    tl = os.path.join(folder, "Timelines", d["id"], "draft_content.json")
    tpj = json.load(open(os.path.join(tpl_folder, "Timelines", "project.json"), encoding="utf-8"))
    tname = tpj["timelines"][0]["name"]
    ok(os.path.isfile(tl) and open(tl, encoding="utf-8").read() == raw and pj["main_timeline_id"] == d["id"]
       and [x["id"] for x in pj["timelines"]] == [d["id"]] and pj["timelines"][0]["name"] == tname,
       f"{label}: Timelines/<id>/draft_content.json = draft_content.json, project.json points at it (one timeline, named like the "
       f"template's: '{tname}')")
    tlj = open(os.path.join(folder, "timeline_layout.json"), encoding="utf-8").read()
    tc = json.load(open(os.path.join(tpl_folder, "draft_content.json"), encoding="utf-8"))
    ok(d["id"] in tlj and tc["id"] not in tlj and tname in tlj, f"{label}: timeline_layout.json names the new timeline (not the template's)")
    ok(all(os.path.isfile(os.path.join(folder, f)) for f in CC.COPY_FILES) and os.path.getsize(os.path.join(folder, "draft_cover.jpg")) > 500,
       f"{label}: the six side files + draft_cover.jpg")
    ids = _all_ids(d)
    ok(len(ids) == len(set(ids)) and all(re.fullmatch(r"[0-9A-F-]{36}", x) for x in ids) and d["id"] != tc["id"],
       f"{label}: {len(ids)} ids, all new, unique, upper-case UUIDs")
    by_id = {x["id"]: (k, x) for k, lst in d["materials"].items() if isinstance(lst, list) for x in lst if isinstance(x, dict) and "id" in x}
    segs = [(t, s) for t in d["tracks"] for s in t["segments"]]
    bad = [s["id"] for t, s in segs if s["material_id"] not in by_id or by_id[s["material_id"]][0] != ("videos" if t["type"] == "video" else "audios")
           or any(r not in by_id for r in s.get("extra_material_refs") or [])]
    ok(not bad, f"{label}: every segment's material and extra_material_refs exist ({len(segs)} segments)")
    stray = sorted(k for k, v in d["materials"].items() if isinstance(v, list) and v and k not in CC.KEEP_REF_KINDS | {"videos", "audios"})
    ok(not stray, f"{label}: only a freshly imported clip's materials ({len(CC.KEEP_REF_KINDS)} kinds): nothing else of the template clip's "
                  "(transitions, animations, effects, grades, chroma key, corners, loudness, noise reduction...)" + (f" {stray}" if stray else ""))
    fresh_bad = []
    for x in d["materials"].get("vocal_separations") or []:
        if x.get("choice") or x.get("production_path") or x.get("removed_sounds"):
            fresh_bad.append(("vocal_separation", x.get("choice")))
    for x in d["materials"].get("canvases") or []:
        if x.get("type") != "canvas_color" or x.get("blur") or x.get("image"):
            fresh_bad.append(("canvas", x.get("type")))
    for x in d["materials"].get("videos") or []:
        mt, st_, va = x.get("matting") or {}, x.get("stable") or {}, x.get("video_algorithm") or {}
        if (mt.get("flag") or mt.get("mask_video_path") or mt.get("path") or st_.get("stable_level") or st_.get("matrix_path") or va.get("path")
                or va.get("algorithms") or va.get("time_range") or va.get("quality_enhance") or x.get("corner_pin") or x.get("surface_trackings")
                or (x.get("beauty_face_auto_preset") or {}).get("preset_id") or (x.get("video_mask_stroke") or {}).get("path")):
            fresh_bad.append(("video material", x.get("material_name")))
    fresh_bad += [("segment", s.get("desc")) for t, s in segs if s.get("desc") or s.get("enable_hsl")]
    fai = d.get("function_assistant_info") or {}
    fresh_bad += [("function assistant", k) for k, v in fai.items() if v is True or (isinstance(v, list) and v)]
    ok(not fresh_bad and "C:/x/" not in raw, f"{label}: no Remove background / Stabilize / Enhance / Retouch / background blur / Isolate voice / "
                                              "grade / processed file of the template's on any clip or sound (fresh-import values)" + (f" {fresh_bad[:3]}" if fresh_bad else ""))
    tt = tc["tracks"]
    tvi = next(i for i, t in enumerate(tt) if t["type"] == "video" and t["segments"])
    pre = [t for t in tt[:tvi] if t["type"] == "video" and not t["segments"]]
    vts = [t for t in d["tracks"] if t["type"] == "video"]
    ok([t["flag"] for t in d["tracks"][:len(pre)]] == [t["flag"] for t in pre] and not any(t["segments"] for t in d["tracks"][:len(pre)])
       and vts[len(pre)]["name"] == "V1 Footage" and all(t["flag"] == tt[tvi]["flag"] for t in vts[len(pre):])
       and all(t["attribute"] == 0 for t in d["tracks"]) and [t["type"] for t in d["tracks"]] == sorted((t["type"] for t in d["tracks"]), key=lambda x: x != "video"),
       f"{label}: the template's track layout ({len(pre)} empty main track(s) first, the clips on flag-{tt[tvi]['flag']} tracks, video then audio), "
       "no track muted / hidden / locked")
    ri = all(s["track_render_index"] == i and s["render_index"] == sum(1 for u in d["tracks"][:i] if u["type"] == t["type"])
             for i, t in enumerate(d["tracks"]) for s in t["segments"])
    ok(ri, f"{label}: every clip's render_index / track_render_index = its track's place (as CapCut writes them)")
    v1 = v1_of(d)
    holes = [(a["target_timerange"], b["target_timerange"]) for a, b in zip(v1, v1[1:])
             if a["target_timerange"]["start"] + a["target_timerange"]["duration"] != b["target_timerange"]["start"]]
    end = v1[-1]["target_timerange"]["start"] + v1[-1]["target_timerange"]["duration"]
    vdur = info["v"]["dur"] or info["dur"]
    tdur = vdur                                     # a long-form video rendered in parts: the timeline keeps the voice-over's clock
    if job.engine() == "long-form":                 # (premiere.lf_timemap - a few frames shorter than the finished video)
        cx = PR.Ctx(job); cx.engine = "long-form"; PR.lf_timemap(cx); tdur = cx.dur
    ok(v1[0]["target_timerange"]["start"] == 0 and not holes and abs(end - tdur * US) <= US / fps + 1 and d["duration"] >= end,
       f"{label}: V1 = {len(v1)} clips from 0 to {end / US:.3f} s (video {vdur:.3f} s" + (f", timeline {tdur:.3f} s" if tdur != vdur else "")
       + "), no hole / overlap" + (f" {holes[:2]}" if holes else ""))
    over, paths, outside = [], set(), []
    for t, s in segs:
        k, mt = by_id[s["material_id"]]
        sr, tr = s["source_timerange"], s["target_timerange"]
        if sr["start"] < 0 or sr["duration"] <= 0 or tr["duration"] <= 0 or sr["start"] + sr["duration"] > mt["duration"]:
            over.append((t.get("name"), sr, mt["duration"]))
        if abs(sr["duration"] - tr["duration"] * float(s.get("speed", 1.0))) > 2 and mt.get("type") != "photo":
            over.append(("speed", t.get("name"), sr, tr))
        paths.add(mt["path"])
    for p in paths:
        pp = os.path.normpath(p)
        if not os.path.isfile(pp) or not pp.startswith(os.path.normpath(kit) + os.sep) or PR.blocked(pp):
            outside.append(p)
    ok(not over, f"{label}: every source range inside its media (and = length x speed)" + (f" {over[:2]}" if over else ""))
    grid = lambda x: x == round(x * fps / US) * US // fps
    off = [(t["name"], s["target_timerange"]) for t, s in segs if not grid(s["target_timerange"]["start"]) or not (
        grid(s["target_timerange"]["start"] + s["target_timerange"]["duration"])
        or abs(s["source_timerange"]["start"] + s["source_timerange"]["duration"] - by_id[s["material_id"]][1]["duration"]) <= 1)]
    ok(not off, f"{label}: every clip starts and ends on a frame the way CapCut writes it (frame x 1e6 // fps; an end at the end of its "
                "media excepted)" + (f" {off[:2]}" if off else ""))
    tb = [x for x in tc["materials"].get("beats") or []]
    bm = d["materials"].get("beats") or []
    am = d["materials"].get("audios") or []
    ok(all(b["user_beats"] == [] and not b["enable_ai_beats"] and not b["ai_beats"]["melody_path"] for b in bm)
       and (not tb or len(bm) == sum(len(t["segments"]) for t in d["tracks"] if t["type"] == "audio"))
       and len({a.get("music_id") for a in am}) == len(am) and not any(a.get("music_id") == x.get("music_id") for a in am for x in tc["materials"]["audios"]
                                                                      if x.get("music_id")),
       f"{label}: every audio clip has its own clean 'beats' (none of the template's marks) and its own music id")
    ok(not outside, f"{label}: all {len(paths)} media paths are files inside the kit, none from a reference / private folder" + (f" {outside[:3]}" if outside else ""))
    vs = [s for t, s in segs if t["type"] == "video"]
    ok(all(s["volume"] == 0 for s in vs), f"{label}: every video clip muted (volume 0) - the sound is on the audio tracks")
    ok(all(s["clip"]["rotation"] == 0 and s["clip"]["alpha"] == 1.0 and not s["clip"]["flip"]["horizontal"] for s in vs)
       and all(by_id[s["material_id"]][1]["crop"] == CC.FULL_CROP and by_id[s["material_id"]][1]["crop_scale"] == 1.0 for s in vs),
       f"{label}: the template's rotation / opacity / flip / crop are not on any clip")
    aus = [s for t, s in segs if t["type"] == "audio"]
    ok(all(0 <= s["volume"] <= CC.MAX_VOL + 1e-6 for s in aus) and all(v <= CC.MAX_VOL + 1e-6 for s in aus for kl in s.get("common_keyframes") or []
                                                                         for k in kl["keyframe_list"] for v in k["values"]),
       f"{label}: {len(aus)} audio clips, every volume and volume keyframe <= +11.9 dB")
    # ---- media panel, project list
    meta = json.load(open(os.path.join(folder, "draft_meta_info.json"), encoding="utf-8"))
    g0 = next(g for g in meta["draft_materials"] if g["type"] == 0)
    ent = {e["file_Path"]: e for e in g0["value"]}
    final_p = CC.fw(os.path.join(kit, *man["final"].split("/")))
    ok(meta["draft_name"] == man["name"] and meta["draft_fold_path"] == CC.fw(folder) and set(ent) == {CC.fw(p) for p in paths} | {final_p}
       and all(by_id[s["material_id"]][1]["local_material_id"] == ent[by_id[s["material_id"]][1]["path"]]["id"] for t, s in segs),
       f"{label}: draft_meta_info.json: name, folder, a media panel entry per file + the finished video ({len(ent)}), ids = the materials'")
    rm = json.load(open(os.path.join(root, "root_meta_info.json"), encoding="utf-8"))
    e0 = rm["all_draft_store"][0]
    ok(e0["draft_name"] == man["name"] and e0["draft_fold_path"] == CC.fw(folder) and e0["draft_id"] == meta["draft_id"] == man["draft_id"]
       and e0["draft_json_file"] == CC.fw(os.path.join(folder, "draft_content.json")) and e0["tm_draft_cloud_entry_id"] == -1
       and rm["all_draft_store"][1:] == store_before["all_draft_store"] and rm["draft_ids"] == store_before["draft_ids"] + 1,
       f"{label}: root_meta_info.json: the new entry on top (no cloud id of the template's), the others unchanged, draft_ids + 1")
    typed = lambda e: [k for k, v in e.items() if (k.startswith(("draft_is_", "pippit_")) and v not in (False, "false", ""))
                       or (k == "draft_enterprise_info" and isinstance(v, dict) and any(v.values())) or (k == "draft_type" and v)]
    ok(not typed(meta) and not typed(e0), f"{label}: draft_meta_info.json and the list entry carry none of the template's project-type / "
                                          "enterprise flags (AI shorts, article, Pippit ...)" + (f" {typed(meta) + typed(e0)}" if typed(meta) + typed(e0) else ""))
    baks = sorted(f for f in os.listdir(root) if f.startswith("root_meta_info.json.bak_"))
    ok(baks and json.load(open(os.path.join(root, baks[-1]), encoding="utf-8")) == store_before, f"{label}: a backup of the old list ({baks[-1] if baks else '-'})")
    ok(Papa Tahibou TALL_reads(folder), f"{label}: the project reads the way Papa Tahibou TALL's make_capcut.py reads a CapCut project (it can be a template itself)")
    # ---- the kit
    rd = open(os.path.join(kit, "READ_ME.txt"), encoding="utf-8").read()
    ok("Projects" in rd and man["name"] in rd and "keep it where it is" in rd and "Link media" in rd and "CapCut 9.6" in rd
       and "File > Import" not in rd and "Premiere" not in rd, f"{label}: READ_ME says where the project is, to keep the folder, Link media, what was tested")
    ok(os.path.getsize(os.path.join(kit, "CREDITS.txt")) > 60 and os.path.isfile(os.path.join(kit, "markers.txt")), f"{label}: CREDITS.txt + markers.txt in the kit")
    if os.path.exists(os.path.join(kit, "captions.srt")):
        srt = open(os.path.join(kit, "captions.srt"), encoding="utf-8-sig").read()
        ok(re.match(r"1\r?\n\d\d:\d\d:\d\d,\d{3} --> \d\d:\d\d:\d\d,\d{3}\r?\n\S", srt) is not None, f"{label}: captions.srt is a valid SRT")
    km = json.load(open(os.path.join(kit, "kit.json"), encoding="utf-8"))
    ok(km["state"] == "done" and km["video"] == job.rel and km["draft_folder"] == folder and not os.path.exists(os.path.join(kit, ".work"))
       and [t["name"] for t in km["tracks"]["video"] + km["tracks"]["audio"]] == [t["name"] for t in d["tracks"] if t["segments"]],
       f"{label}: kit.json done, names the video, the project folder and every track")
    return d, by_id


# ------------------------------------------------------------------ against the Premiere export of the same video
def cross_check(d, by_id, man, label, target, tmp):
    import premiere_selftest as PT
    out = os.path.join(tmp, "pp_" + re.sub(r"[^\w-]+", "_", target))
    PR.export(target, out=out, force=True, quiet=True)
    seq, files, pfps = PT._xml(out)
    vt = seq.findall("media/video/track")
    p_v1 = [int(c.find("start").text) for c in vt[0].findall("clipitem")]
    c_v1 = [s["target_timerange"]["start"] for s in v1_of(d)]
    ok(len(p_v1) == len(c_v1) and all(abs(a / pfps - b / US) <= 1.0 / pfps + 1e-3 for a, b in zip(p_v1, c_v1)),
       f"{label}: V1 = Premiere's V1 ({len(c_v1)} cuts at the same times)")
    p_v2 = len(vt[1].findall("clipitem"))
    c_v2 = sum(len(t["segments"]) for t in d["tracks"] if t["type"] == "video" and t["name"].startswith("V2"))
    ok(p_v2 == c_v2, f"{label}: V2 = Premiere's V2 ({c_v2} graphics pieces)")
    pa = []
    for tr in seq.findall("media/audio/track"):
        for c in tr.findall("clipitem"):
            if c.findtext("sourcetrack/trackindex") != "1":
                continue
            val, keys = PT._param(c, "level")
            pa.append((int(c.find("start").text) / pfps, (int(c.find("end").text) - int(c.find("start").text)) / pfps, float(val),
                       c.findtext("enabled") != "FALSE", bool(keys), c.findtext("name"), bool(keys) and keys[-1][1] == 0.0))
    ca = [(s["target_timerange"]["start"] / US, s["target_timerange"]["duration"] / US, s["volume"], s["last_nonzero_volume"],
           bool(s.get("common_keyframes")), s) for t in d["tracks"] if t["type"] == "audio" for s in t["segments"]]
    miss, used, fades, fade_bad = [], set(), 0, []
    for st, du, lv, on, kf, nm, off_end in pa:
        hit = None
        for i, (cs, cd, cv, cl, ck, _) in enumerate(ca):
            if i in used or abs(cs - st) > 1.0 / pfps + 1e-3 or abs(cd - du) > 2.0 / pfps + 1e-3:
                continue
            want = lv if on else 0.0
            if abs(cv - want) <= max(0.012 * want, 1e-4) and (on or abs(cl - lv) <= max(0.012 * lv, 1e-4) or lv == 0):
                hit = i; break
        if hit is None:
            miss.append((nm, round(st, 3), round(lv, 4), on))
        else:
            used.add(hit)
            if on and kf and not ca[hit][4]:
                miss.append((nm, "keyframes"))
            if on and off_end:                       # a fade to silence at the clip's end: it must end at 0 in CapCut too
                fades += 1
                seg = ca[hit][5]
                kl = next((k["keyframe_list"] for k in seg.get("common_keyframes") or [] if k["property_type"] == "KFTypeVolume"), [])
                if not kl or kl[-1]["values"][0] != 0.0 or kl[-1]["time_offset"] < seg["target_timerange"]["duration"] - US / d["fps"] - 1000:
                    fade_bad.append((nm, round(st, 3), (kl[-1]["values"][0], kl[-1]["time_offset"]) if kl else None,
                                     seg["target_timerange"]["duration"]))
    ok(not miss and len(ca) == len(pa), f"{label}: every audio clip of the Premiere export at the same time, length and level ({len(pa)}; "
                                        "Premiere's switched-off clips muted at volume 0, their level kept)" + (f" {miss[:3]} ({len(ca)} vs {len(pa)})" if miss or len(ca) != len(pa) else ""))
    ok(not fade_bad, f"{label}: every fade to silence of the Premiere export ends at volume 0 in the last frame of its CapCut clip ({fades})"
                     + (f" {fade_bad[:3]}" if fade_bad else ""))
    return out


def camera_check(d, by_id, man, label, n_samples=14):
    """frames of the finished video vs V1 drawn the way CapCut places a clip: scale 1.0 = fitted inside the canvas, position in
    half-canvas units (y up), keyframes linear from the segment start"""
    import numpy as np, cv2
    import premiere_selftest as PT
    W, H = d["canvas_config"]["width"], d["canvas_config"]["height"]
    final = os.path.join(man["kit"], *man["final"].split("/"))
    v1 = v1_of(d)
    v2 = [(s["target_timerange"]["start"], s["target_timerange"]["start"] + s["target_timerange"]["duration"]) for t in d["tracks"]
          if t["type"] == "video" and t["name"].startswith("V2") for s in t["segments"]]
    edit = os.path.splitext(os.path.basename(final))[0].lower() + "_edit.mp4"      # the editing copy of the finished video (premiere.edit_copy)
    clips = [s for s in v1 if os.path.normpath(by_id[s["material_id"]][1]["path"]) != os.path.normpath(final)
             and os.path.basename(by_id[s["material_id"]][1]["path"]).lower() != edit and by_id[s["material_id"]][1]["type"] == "video"]
    moving = [s for s in clips if s.get("common_keyframes") or abs(s["clip"]["scale"]["x"] - 1) > 0.005 or s["clip"]["transform"]["y"]]
    if not moving:
        return None
    cand = []
    for s in clips:
        a, du = s["target_timerange"]["start"], s["target_timerange"]["duration"]
        for u in (0.3, 0.8):
            t = a + int(du * u)
            if du >= 4 * US / 30 and not any(x - 0.07 * US <= t < y + 0.07 * US for x, y in v2):
                cand.append((t, s))
    if not cand:
        return None
    pick = [cand[int(i * len(cand) / min(n_samples, len(cand)))] for i in range(min(n_samples, len(cand)))]
    q = 180.0 / W
    Wq, Hq = int(W * q), int(H * q)
    res = []
    for t, s in pick:
        m = by_id[s["material_id"]][1]
        sw, sh = m["width"], m["height"]
        off = t - s["target_timerange"]["start"]
        sc = _at_kf(s, "KFTypeScaleX", s["clip"]["scale"]["x"], off)
        tx = _at_kf(s, "KFTypePositionX", s["clip"]["transform"]["x"], off)
        ty = _at_kf(s, "KFTypePositionY", s["clip"]["transform"]["y"], off)
        src_t = (s["source_timerange"]["start"] + off * float(s.get("speed", 1.0))) / US
        fin = PT._gray(final, t / US, Wq, Hq)
        big = PT._gray(m["path"], src_t, int(sw * q * 1.6) // 2 * 2, int(sh * q * 1.6) // 2 * 2)
        if fin is None or big is None:
            continue
        fit = min(W / sw, H / sh)

        def draw(k, x_, y_):
            w_, hh = max(2, int(round(sw * k * fit * q))), max(2, int(round(sh * k * fit * q)))
            img = cv2.resize(big, (w_, hh), interpolation=cv2.INTER_AREA)
            cx, cy = (W / 2 + x_ * W / 2) * q, (H / 2 - y_ * H / 2) * q
            x0, y0 = int(round(cx - w_ / 2)), int(round(cy - hh / 2))
            out = np.zeros((Hq, Wq), np.float32)
            ax, ay, bx, by = max(0, x0), max(0, y0), min(Wq, x0 + w_), min(Hq, y0 + hh)
            if bx > ax and by > ay:
                out[ay:by, ax:bx] = img[ay - y0:by - y0, ax - x0:bx - x0]
            return out
        e = PT._ncc(fin, draw(sc, tx, ty))
        alt = max(PT._ncc(fin, draw(sc * 1.07, tx * 1.07, ty * 1.07)), PT._ncc(fin, draw(sc / 1.07, tx / 1.07, ty / 1.07)))
        res.append(e >= alt - 0.004)
    good = sum(res)
    ok(res and good >= 0.8 * len(res), f"{label}: CAMERA - V1 drawn the CapCut way matches the finished frame in {good} of {len(res)} frames "
                                       "(better than 7 % bigger or smaller)")
    return good, len(res)


# ------------------------------------------------------------------ refusals, names, failures
def _store(root):
    return json.load(open(os.path.join(root, "root_meta_info.json"), encoding="utf-8"))


def _raises(code, fn):
    try:
        fn()
    except CC.CapCutError as e:
        return e.code == code, str(e)
    except Exception as e:                           # noqa: BLE001
        return False, repr(e)
    return False, "no error"


def refusal_checks(base, target):
    print("== refusals: CapCut open, no / locked template, names, a failed list update")
    job = PR.Job(target)
    real_running = CC.capcut_running
    try:
        root = make_drafts(os.path.join(base, "r1"))
        before, h = tree_hash(root), None
        CC.capcut_running = lambda: True
        good, msg = _raises("running", lambda: CC.export(target, drafts=root, again=True, quiet=True))
        ok(good and "close it" in msg and tree_hash(root) == before, f"CapCut open: refused before anything is built ({msg[:70]}...)")
        CC.capcut_running = real_running
        calls = {"n": 0}

        def late():                                    # closed at the start, opened while the project is being made
            calls["n"] += 1
            return calls["n"] > 1
        CC.capcut_running = late
        kits0 = set(os.listdir(CC.kits_dir(job))) if os.path.isdir(CC.kits_dir(job)) else set()
        good, msg = _raises("running", lambda: CC.export(target, drafts=root, again=True, quiet=True))
        kits1 = {k for k in os.listdir(CC.kits_dir(job)) if os.path.isdir(os.path.join(CC.kits_dir(job), k))} - kits0
        ok(good and tree_hash(root) == before and not kits1, "CapCut opened while it was being made: nothing added to CapCut, the unfinished kit removed")
        CC.capcut_running = lambda: False
        real_add = CC._add_to_list

        def boom(*a, **k):
            raise OSError("disk full (test)")
        CC._add_to_list = boom
        try:
            CC.export(target, drafts=root, again=True, quiet=True)
            failed = False
        except OSError:
            failed = True
        CC._add_to_list = real_add
        kits2 = {k for k in os.listdir(CC.kits_dir(job)) if os.path.isdir(os.path.join(CC.kits_dir(job), k))} - kits0
        ok(failed and tree_hash(root) == before and not kits2, "the project list cannot be written: the new project folder is taken out again, "
                                                               "the list and the kit untouched / removed, no temp folder")
        good, msg = _raises("name_taken", lambda: CC.export(target, "My holiday edit", drafts=root, quiet=True))
        ok(good and tree_hash(root) == before, f"an explicit name that is taken (a project's name in CapCut) is refused, nothing written")
        good, msg = _raises("name_taken", lambda: CC.export(target, "0717", drafts=root, quiet=True))
        ok(good and tree_hash(root) == before, "an explicit name that is an existing project folder is refused too")
        good, msg = _raises("locked", lambda: CC.export(target, drafts=root, template="Locked newer", again=True, quiet=True))
        ok(good and "encrypt" in msg, "--template naming the encrypted project: refused, says it is encrypted")
        good, msg = _raises("no_template", lambda: CC.export(target, drafts=root, template="nothing like this", again=True, quiet=True))
        ok(good and "no CapCut project called" in msg, "--template naming no project: refused in plain words")
        rows = CC.list_templates(root)
        ok([os.path.basename(r[0]) for r in rows] == ["0717", "0512", "0901", "1003"] and [r[2] for r in rows] == [True, True, False, False]
           and "no audio" in rows[2][3] and rows[3][3].startswith("locked"),
           "the newest usable project is the template; the newer encrypted one and the one without audio are skipped, with their reason")
        # only encrypted / nothing usable / nothing at all
        r2 = make_drafts(os.path.join(base, "r2"), kinds=(("a1", "Enc 1", "locked"), ("a2", "Enc 2", "locked")))
        good, msg = _raises("locked", lambda: CC.export(target, drafts=r2, again=True, quiet=True))
        ok(good and "encrypts" in msg and "Premiere" in msg, f"only encrypted projects: refused as 'locked' ({msg[:60]}...)")
        r3 = make_drafts(os.path.join(base, "r3"), kinds=(("b1", "Only a clip", "noaudio"),))
        good, msg = _raises("no_template", lambda: CC.export(target, drafts=r3, again=True, quiet=True))
        ok(good and "video clip AND any audio file" in msg and "Only a clip" in msg, "a project without audio: refused with the steps to make a template")
        r4 = os.path.join(base, "r4", "com.lveditor.draft"); os.makedirs(r4)
        good, msg = _raises("no_template", lambda: CC.export(target, drafts=r4, again=True, quiet=True))
        ok(good, "an empty projects folder: refused with the steps")
        good, msg = _raises("no_capcut", lambda: CC.export(target, drafts=os.path.join(base, "nothing_here"), again=True, quiet=True))
        ok(good and "install CapCut" in msg, "no CapCut projects folder: refused (install CapCut)")
        real_link, real_du = CC._can_link, shutil.disk_usage
        CC._can_link = lambda f: False
        shutil.disk_usage = lambda p: shutil._ntuple_diskusage(10**12, 10**12 - 5 * 2**20, 5 * 2**20)
        try:
            good, msg = _raises("disk", lambda: CC.export(target, drafts=root, again=True, quiet=True))
        finally:
            CC._can_link, shutil.disk_usage = real_link, real_du
        kits3 = {k for k in os.listdir(CC.kits_dir(job)) if os.path.isdir(os.path.join(CC.kits_dir(job), k))} - kits0
        ok(good and " MB of clips must be copied" in msg and tree_hash(root) == before and not kits3,
           f"a drive that cannot hard-link and too little free space: refused in plain words, nothing left ({msg[:60]}...)")
        old, new = os.path.join(root, CC.TMP + "oldcrash"), os.path.join(root, CC.TMP + "running")
        os.makedirs(old); os.makedirs(new)
        os.utime(old, (time.time() - 7200, time.time() - 7200))
        m = CC.export(target, drafts=root, again=True, quiet=True)
        ok(not os.path.exists(old) and os.path.isdir(new) and os.path.isdir(m["draft_folder"]),
           "a crashed build's temp folder (> 1 h old) is swept from CapCut's projects folder, a fresh one is left alone")
        shutil.rmtree(new, ignore_errors=True)
        shutil.rmtree(m["kit"], ignore_errors=True)
        r = subprocess.run([sys.executable, "-m", "studio.capcut", "--check", "--drafts", root], capture_output=True, text=True, cwd=ROOT,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"), encoding="utf-8")
        flat_before = _store(root)
        m = CC.export(target, drafts=root, template="Older layout", again=True, quiet=True)
        d = json.load(open(os.path.join(m["draft_folder"], "draft_content.json"), encoding="utf-8"))
        ok(d["tracks"][0]["name"] == "V1 Footage" and all(t["flag"] == 0 for t in d["tracks"]) and m["template"] == "Older layout"
           and len(_store(root)["all_draft_store"]) == len(flat_before["all_draft_store"]) + 1,
           "--template \"Older layout\" (one flag-0 video track, no empty main track): its own layout is followed")
        shutil.rmtree(m["kit"], ignore_errors=True)
        ok(r.returncode == 0 and "format template: My holiday edit" in r.stdout and "Locked newer  (locked" in r.stdout
           and "Clip only  (no audio" in r.stdout, "the console: --check lists the projects, why each cannot be the template, and the one it uses")
        r5 = make_drafts(os.path.join(base, "r5"), kinds=(("c1", "Mine", "ok"),))
        open(os.path.join(r5, "root_meta_info.json"), "wb").write(os.urandom(300))
        b5 = tree_hash(r5)
        good, msg = _raises("locked", lambda: CC.export(target, drafts=r5, again=True, quiet=True))
        ok(good and tree_hash(r5) == b5, "an encrypted project list: refused before anything is written")
        # CapCut updated to an encrypting version: the member's NEWEST project is encrypted, older plain ones are left
        r6 = make_drafts(os.path.join(base, "r6"), kinds=(("e1", "Mine", "ok"), ("e2", "After the update", "locked")))
        b6 = tree_hash(r6)
        good, msg = _raises("locked", lambda: CC.export(target, drafts=r6, again=True, quiet=True))
        c6 = CC.check(r6)
        ok(good and "After the update" in msg and "encrypt" in msg and tree_hash(r6) == b6 and c6["reason"] == "locked"
           and "After the update" in c6.get("error", "") and CC.pick_template(r6, "Mine").name == "Mine",
           f"the newest project encrypted, an older plain one left: refused (never the old one as the template), --check names it ({msg[:70]}...)")
        r7 = make_drafts(os.path.join(base, "r7"), kinds=(("g1", "Mine", "ok"), ("g2", "Half saved", "ok")))
        open(os.path.join(r7, "g2", "draft_content.json"), "w", encoding="utf-8").write('{"tracks": [{"type": "video", "segm')
        rows7 = {os.path.basename(f): r for f, _, _, r in CC.list_templates(r7)}
        ok(CC.pick_template(r7).name == "Mine" and "cannot be read" in rows7.get("g2", ""),
           "a newest project cut short (damaged / half saved) says nothing of the format: skipped, the older plain one is the template")
        # the member moved CapCut's Draft location: the project goes THERE, not into the old default folder CapCut no longer reads
        la = os.path.join(base, "la")
        stale = make_drafts(os.path.join(la, "CapCut", "User Data", "Projects"))            # = the default folder, with an old project
        moved = make_drafts(os.path.join(base, "D_drive", "CapCut"), kinds=(("m1", "On D", "ok"),))
        cfg = os.path.join(la, "CapCut", "User Data", "Config"); os.makedirs(cfg)
        open(os.path.join(cfg, "globalSetting"), "w", encoding="utf-8").write("[General]\ncurrentCustomDraftPath=" + moved.replace("\\", "\\\\") + "\n")
        hs = tree_hash(stale)
        saved = {k: os.environ.get(k) for k in ("LOCALAPPDATA", CC.ENV_DRAFTS)}
        os.environ["LOCALAPPDATA"] = la
        os.environ.pop(CC.ENV_DRAFTS, None)
        try:
            n0 = len(_store(moved)["all_draft_store"])
            ok(CC.locate() == (moved, "setting") if os.name == "nt" else True, "the page / console find CapCut's projects in its Draft location")
            if os.name == "nt":
                m = CC.export(target, again=True, quiet=True)
                c = CC.check()
                ok(os.path.dirname(m["draft_folder"]) == moved and len(_store(moved)["all_draft_store"]) == n0 + 1 and tree_hash(stale) == hs
                   and m["drafts_from"] == "setting" and any(moved in x and "Draft location" in x for x in m["plain"])
                   and CC.latest(target)["draft_folder"] == m["draft_folder"] and c["root"] == moved and c["root_from"] == "setting"
                   and c["template"] == "On D", "Draft location moved: the project is made in it (template from it too), the old default "
                                                "folder untouched, the page says where, --check shows the folder and why")
                shutil.rmtree(m["kit"], ignore_errors=True)
        finally:
            for k, v in saved.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
    finally:
        CC.capcut_running = real_running


def name_checks():
    print("== names and folders")
    ok(CC.folder_name('My "best" video: part 1/2?') == "My best video part 1 2" and CC.folder_name("CON") == "CON_"
       and CC.folder_name("  ...  ") == "Project" and CC.folder_name("end dots...") == "end dots",
       "folder names are safe on Windows and Mac (no : / ? \" , no reserved name, no trailing dot)")
    ok(CC.drafts_root("Windows", {"LOCALAPPDATA": r"C:\Users\x\AppData\Local"}) == os.path.join(r"C:\Users\x\AppData\Local", "CapCut", "User Data",
                                                                                                "Projects", "com.lveditor.draft"),
       "Windows: %LOCALAPPDATA%\\CapCut\\User Data\\Projects\\com.lveditor.draft")
    ok(CC.drafts_root("Darwin", {}, home="/Users/x") == os.path.join("/Users/x", "Movies", "CapCut", "User Data", "Projects", "com.lveditor.draft"),
       "Mac: ~/Movies/CapCut/User Data/Projects/com.lveditor.draft")
    ok(CC.drafts_root("Linux", {}) is None and CC.drafts_root("Linux", {CC.ENV_DRAFTS: "/tmp/x"}) == os.path.abspath("/tmp/x"),
       "Linux: no CapCut desktop (unless YTA_CAPCUT_DRAFTS says where)")
    # CapCut's own Draft location (Settings -> Draft location: a Qt ini line in User Data/Config/globalSetting, doubled backslashes)
    tmp = tempfile.mkdtemp(prefix="cc_setting_")
    try:
        def setting(base, line):
            cfg = os.path.join(base, "Config"); os.makedirs(cfg, exist_ok=True)
            open(os.path.join(cfg, "globalSetting"), "w", encoding="utf-8").write(f"[General]\nscreenRecordLocation=C:/x\n{line}\ncacheDate=30\n")
        la = os.path.join(tmp, "Local")
        ud = os.path.join(la, "CapCut", "User Data")
        default = os.path.join(ud, "Projects", "com.lveditor.draft")
        ok(CC.locate("Windows", {"LOCALAPPDATA": la}) == (default, "default"), "Windows, no settings file: CapCut's default folder")
        setting(ud, "currentCustomDraftPath=D:\\\\CapCut\\\\My Drafts")
        ok(CC.locate("Windows", {"LOCALAPPDATA": la}) == ("D:\\CapCut\\My Drafts", "setting"),
           "Windows: the Draft location the member set in CapCut (currentCustomDraftPath, its doubled backslashes read back)")
        setting(ud, 'currentCustomDraftPath="E:\\\\Vid\\xe9os, 2026\\\\Drafts"')
        ok(CC.drafts_root("Windows", {"LOCALAPPDATA": la}) == "E:\\Vidéos, 2026\\Drafts", "a quoted Draft location with a Qt \\x escape (é) and a comma")
        setting(ud, "currentCustomDraftPath=" + default.replace("\\", "\\\\"))
        ok(CC.locate("Windows", {"LOCALAPPDATA": la}) == (default, "default"), "a Draft location that is CapCut's default counts as the default")
        setting(ud, "currentCustomDraftPath=")
        ok(CC.locate("Windows", {"LOCALAPPDATA": la}) == (default, "default"), "an empty Draft location: CapCut's default folder")
        ok(CC.locate("Windows", {"LOCALAPPDATA": la, CC.ENV_DRAFTS: tmp})[1] == "env", "YTA_CAPCUT_DRAFTS still wins")
        home = os.path.join(tmp, "mac")
        setting(os.path.join(home, "Movies", "CapCut", "User Data"), "currentCustomDraftPath=/Volumes/Ext/CapCut Drafts")
        ok(CC.locate("Darwin", {}, home=home) == ("/Volumes/Ext/CapCut Drafts", "setting"), "Mac: the Draft location from the same settings file")
        gone = os.path.join(tmp, "not_connected", "Drafts")
        real_locate = CC.locate
        CC.locate = lambda *a, **k: (gone, "setting")
        try:
            good, msg = _raises("no_capcut", lambda: CC._need_capcut(gone))
        finally:
            CC.locate = real_locate
        ok(good and "Draft location" in msg and "connect" in msg, f"a Draft location that is not there (a drive not connected): refused in plain words ({msg[:60]}...)")
        # long titles: " 2", " 3" always fit in the 80-character folder name
        for n in (78, 79, 80, 95):
            title = ("The Untold Story of the Ship That Vanished Without a Trace in the North Atlantic From New York Harbor " * 2)[:n]
            title = title[:-1] + "x" if title.endswith(" ") else title
            root = os.path.join(tmp, f"names{n}"); os.makedirs(root)
            store, names = {"all_draft_store": []}, []
            for _ in range(3):
                nm = CC.pick_name(root, store, None, title)
                os.makedirs(os.path.join(root, CC.folder_name(nm)))
                store["all_draft_store"].append({"draft_name": nm, "draft_fold_path": CC.fw(os.path.join(root, CC.folder_name(nm)))})
                names.append(nm)
            ok(len({CC.folder_name(x).lower() for x in names}) == 3 and names[1].endswith(" 2") and names[2].endswith(" 3")
               and all(len(CC.folder_name(x)) <= 80 for x in names), f"a {n}-character title made 3 times: 3 projects ({names[1][-12:]!r}, {names[2][-12:]!r})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # keyframes at a clip's snapped ends: a fade's 'off' at the cue's own end is kept (the end is rounded to a frame, the key is not)
    D = CC.Draft.__new__(CC.Draft); D.fps = 30
    lin = lambda db: 0.0 if db == "off" else round(10 ** (float(db) / 20), 6)
    st, en = D.frames(14.0, 15.045)
    ks = D._offsets([(14.0, -6.0), (14.895, -6.0), (15.045, "off")], st, en - st, lin, D.tol())
    st2, en2 = D.frames(4.0, 5.075)                                      # a cue cut at a scene cut: t1 = cut + 0.075 s, 2.25 frames
    ks2 = D._offsets([(4.0, 0.0), (4.925, 0.0), (5.075, "off")], st2, en2 - st2, lin, D.tol())
    st3, en3 = D.frames(10.02, 11.0)                                     # a start rounded up past its first key
    ks3 = D._offsets([(10.02, "off"), (10.2, 0.0)], st3, en3 - st3, lin, D.tol())
    ks4 = D._offsets([(14.0, -6.0), (15.045 + 0.07, "off")], st, en - st, lin, D.tol())
    ok(ks[-1] == (en - st, 0.0) and len(ks) == 3 and ks2[-1] == (en2 - st2, 0.0) and ks3[0] == (0, 0.0) and len(ks4) == 1,
       f"keyframes: a fade's 'off' up to a frame past the snapped end lands on the last frame (15.045 s -> {(en - st) / US:.4f} s into the "
       "clip, at 0); a first key up to a frame before a rounded-up start lands on 0; one 2 frames out stays out")
    real = subprocess.run

    def broken(*a, **k):
        raise FileNotFoundError("tasklist")
    subprocess.run = broken
    try:
        r = CC.capcut_running()
    finally:
        subprocess.run = real
    ok(r is False and CC.capcut_running() in (True, False), "the CapCut-running check: a check that fails counts as 'not running'")


def _strip_audio(p):
    """a project file without its audio track (a leftover / lagging copy: read, it would say 'no audio file')"""
    j = json.load(open(p, encoding="utf-8"))
    j["tracks"] = [t for t in j["tracks"] if t["type"] != "audio"]
    open(p, "w", encoding="utf-8").write(json.dumps(j, separators=(",", ":")))


def _strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from _strings(v)


def _summary(d, *bases):
    """what CapCut plays, without ids: every track (type, name, flag) and clip (cut, source range, speed, volume, zoom / position, every
    keyframe, its file inside the kit - or inside the project's own copy of it (CapCut for Mac: man["inside"]) -, its side-material
    kinds), the canvas, fps, length"""
    by_id = {x["id"]: (k, x) for k, lst in d["materials"].items() if isinstance(lst, list) for x in lst if isinstance(x, dict) and "id" in x}
    pre = [CC.fw(b) + "/" for b in bases if b]
    rel = lambda p: next((p[len(b):] for b in pre if p.startswith(b)), "OUTSIDE " + p)
    out = []
    for t in d["tracks"]:
        segs = []
        for s in t["segments"]:
            m = by_id[s["material_id"]][1]
            kfs = [(kl["property_type"], [(k["time_offset"], k["values"]) for k in kl["keyframe_list"]]) for kl in s.get("common_keyframes") or []]
            segs.append((s["target_timerange"], s["source_timerange"], s.get("speed"), s.get("volume"), s.get("last_nonzero_volume"),
                         (s.get("clip") or {}).get("scale"), (s.get("clip") or {}).get("transform"), kfs,
                         rel(m["path"]), m.get("type"), m.get("duration"),
                         sorted(by_id[r][0] for r in s.get("extra_material_refs") or [])))
        out.append((t["type"], t["name"], t.get("flag"), segs))
    return out, d["canvas_config"], d["fps"], d["duration"]


class _Inside:
    """CapCut for Mac as a member gets it: the project carries its own copy of its media (capcut.media_inside). main() pins the kit
    layout ($YTA_CAPCUT_INSIDE=0) for the checks written for it, so they also pass on a real Mac; the Mac checks lift the pin."""

    def __enter__(self):
        self.saved = os.environ.pop(CC.ENV_INSIDE, None)

    def __exit__(self, *a):
        if self.saved is not None:
            os.environ[CC.ENV_INSIDE] = self.saved


def _own_copies(man, paths):
    """the project's paths that are NOT its own copies of the kit's files (<project>/Resources/yta_kit/<the kit's relative path>,
    spelled as CapCut spells its projects folder, there on disk with the kit file's size) - [] = every one is"""
    ins = (man.get("inside") or "?") + "/"
    on_disk = lambda p: os.path.join(man["draft_folder"], *CC.INSIDE, *p[len(ins):].split("/"))
    in_kit = lambda p: os.path.join(man["kit"], *p[len(ins):].split("/"))
    return [p for p in paths if not (p.startswith(ins) and os.path.isfile(on_disk(p)) and os.path.isfile(in_kit(p))
                                     and os.path.getsize(on_disk(p)) == os.path.getsize(in_kit(p)))]


def mac_unit_checks():
    print("== CapCut for Mac: its folders, the running check, the Mac words, which project file is read")
    tmp = tempfile.mkdtemp(prefix="cc_mac_")
    saved = os.environ.pop(CC.ENV_SYSTEM, None)
    try:
        home = os.path.join(tmp, "home")
        movies = os.path.join(home, "Movies", "CapCut", "User Data", "Projects", "com.lveditor.draft")
        cont = os.path.join(home, *CC.MAC_CONTAINER, "Projects", "com.lveditor.draft")
        ok(CC.locate("Darwin", {}, home=home) == (movies, "default"), "Mac, nothing yet: ~/Movies/CapCut/User Data/Projects/com.lveditor.draft")
        os.makedirs(cont); open(os.path.join(cont, "root_meta_info.json"), "w").write('{"all_draft_store":[]}')
        r1 = CC.locate("Darwin", {}, home=home)
        os.makedirs(movies)
        r2 = CC.locate("Darwin", {}, home=home)
        ok(r1 == (cont, "container") and r2 == (cont, "container"), "Mac App Store build whose projects live ONLY in its sandbox container "
                                                                    "(~/Library/Containers/com.lemon.lvoverseas/...): that folder, also next to an empty ~/Movies one")
        open(os.path.join(movies, "root_meta_info.json"), "w").write('{"all_draft_store":[]}')
        calls, real_isfile, real_isdir = [], os.path.isfile, os.path.isdir
        os.path.isfile = lambda p: (calls.append(str(p)), real_isfile(p))[1]
        os.path.isdir = lambda p: (calls.append(str(p)), real_isdir(p))[1]
        try:
            r3 = CC.locate("Darwin", {}, home=home)
        finally:
            os.path.isfile, os.path.isdir = real_isfile, real_isdir
        ok(r3 == (movies, "default") and not any("Containers" in p for p in calls),
           "Mac: ~/Movies holds the project list -> that folder, and the container is never looked at (macOS 14+ would ask the member)")
        cfg = os.path.join(home, "Movies", "CapCut", "User Data", "Config"); os.makedirs(cfg)
        ok(CC.drafts_note("default", "Darwin", home) and "Draft location" in CC.drafts_note("default", "Darwin", home)
           and CC.drafts_note("default", "Windows", home) is None and CC.drafts_note("setting", "Darwin", home) is None,
           "Mac: no CapCut settings file -> a plain line (tell Claude a moved Draft location); never on Windows")
        open(os.path.join(cfg, "globalSetting"), "w", encoding="utf-8").write("[General]\ncurrentCustomDraftPath=~/CapCut Drafts\n")
        ok(CC.locate("Darwin", {}, home=home) == (os.path.expanduser("~/CapCut Drafts"), "setting") and CC.drafts_note("default", "Darwin", home) is None,
           "Mac: the Draft location in ~/Movies/CapCut/User Data/Config/globalSetting ('~/' expanded); with the file there, no extra line")
        open(os.path.join(cfg, "globalSetting"), "w", encoding="utf-8").write("[General]\ncurrentCustomDraftPath=" + CC.fw(movies) + "\n")
        ok(CC.locate("Darwin", {}, home=home) == (movies, "default"), "Mac: a Draft location that is CapCut's usual folder counts as the default")
        with _Inside():
            res = {"Mac": CC.media_inside("Darwin") is True, "Windows": CC.media_inside("Windows") is False}
            try:
                os.environ[CC.ENV_INSIDE] = "1"; res["forced on"] = CC.media_inside("Windows") is True
                os.environ[CC.ENV_INSIDE] = "0"; res["forced off"] = CC.media_inside("Darwin") is False
            finally:
                os.environ.pop(CC.ENV_INSIDE, None)
        ok(all(res.values()), "Mac: every CapCut project carries its own copy of its media (CapCut for Mac only reads its own folders - the "
                              "App Store build is sandboxed), wherever the studio is; Windows never; $YTA_CAPCUT_INSIDE=1 / 0 forces it"
           + (f" {[k for k, v in res.items() if not v]}" if not all(res.values()) else ""))
        # the running check (pgrep / ps answers simulated)
        seen = []

        def runner(codes, ps=""):
            def run(args, **k):
                seen.append(args)
                if args[0] == "pgrep":
                    rc = codes.pop(0)
                    if rc is None:
                        raise FileNotFoundError("pgrep")
                    return type("R", (), {"returncode": rc, "stdout": b""})()
                if ps is None:
                    raise FileNotFoundError("ps")
                return type("R", (), {"returncode": 0, "stdout": ps})()
            return run
        helper = "/Applications/CapCut.app/Contents/Frameworks/CapCut Helper (Renderer).app/Contents/MacOS/CapCut Helper (Renderer)\n/bin/zsh\n"
        cases = [([0], "", True), ([1, 0], "", True), ([1, 1], "", False), ([2, 3], "/Applications/CapCut.app/Contents/MacOS/CapCut\n", True),
                 ([None, None], helper, False), ([None, None], "/usr/sbin/cfprefsd\ncapcut\n", True), ([None, None], None, False)]
        res = [REAL_RUNNING("Darwin", runner(list(c), ps)) is want for c, ps, want in cases]
        ok(all(res) and seen[0] == ["pgrep", "-i", "-x", "capcut"]
           and any(a[:3] == ["pgrep", "-i", "-f"] and "CapCut\\.app/Contents/MacOS" in a[3] for a in seen),
           f"Mac running check: pgrep -i -x capcut (any case), then anything inside CapCut.app/Contents/MacOS, then ps when pgrep cannot "
           f"answer; CapCut's helpers are not CapCut; a check that fails = not running ({sum(res)}/{len(res)})")
        # the words
        nt = CC.for_system(CC.NO_TEMPLATE, "Darwin")
        ok(CC.for_system(CC.RUNNING, "Windows") == CC.RUNNING and CC.for_system(CC.NO_TEMPLATE, "Windows") == CC.NO_TEMPLATE
           and all("close it" in CC.for_system(m, "Darwin") and "Cmd+Q" in CC.for_system(m, "Darwin") for m in (CC.RUNNING, CC.RUNNING_LATE))
           and "Quit CapCut" in nt and "Cmd+Q" in nt and "closing its window is not enough" in nt and "video clip AND any audio file" in nt
           and "close CapCut, then" not in nt, "Mac words: 'close CapCut' says how to quit it (CapCut menu -> Quit CapCut / Cmd+Q - closing "
                                               "its window is not enough); Windows: the same text as before")
        os.environ[CC.ENV_SYSTEM] = "Darwin"
        good, msg = _raises("no_template", lambda: CC._none_usable([]))
        os.environ[CC.ENV_SYSTEM] = "Windows"            # (not unset: on a real Mac that is a Mac again)
        good2, msg2 = _raises("no_template", lambda: CC._none_usable([]))
        os.environ.pop(CC.ENV_SYSTEM, None)
        ok(good and "Cmd+Q" in msg and good2 and msg2 == CC.NO_TEMPLATE, "the refusals use the Mac words on a Mac only ($YTA_CAPCUT_SYSTEM, the selftest's switch)")
        # which project file is read
        pf = os.path.join(tmp, "pf")

        def proj(name, files, nested=(), main="TL1"):
            d = os.path.join(pf, name)
            os.makedirs(os.path.join(d, "Timelines", main), exist_ok=True)
            json.dump({"main_timeline_id": main, "timelines": [{"id": main}]}, open(os.path.join(d, "Timelines", "project.json"), "w"))
            for f, t in files:
                open(os.path.join(d, f), "w").write("{}"); os.utime(os.path.join(d, f), (t, t))
            for f, t in nested:
                p = os.path.join(d, "Timelines", main, f); open(p, "w").write("{}"); os.utime(p, (t, t))
            return d
        T0 = time.time() - 1000
        mf = lambda d: (lambda r: (os.path.relpath(r[0], d).replace("\\", "/"), r[1], r[2]) if r else None)(CC._main_file(d))
        res = {
            "mac": mf(proj("mac", [("draft_info.json", T0)])) == ("draft_info.json", "draft_info.json", ["draft_info.json"]),
            "both, info newer": mf(proj("b1", [("draft_content.json", T0), ("draft_info.json", T0 + 5)])) == ("draft_info.json", "draft_info.json", list(CC.MAIN_FILES)),
            "both, content newer": mf(proj("b2", [("draft_content.json", T0 + 5), ("draft_info.json", T0)]))[:2] == ("draft_content.json", "draft_content.json"),
            "both, same time": mf(proj("b3", [("draft_content.json", T0), ("draft_info.json", T0)]))[:2] == ("draft_content.json", "draft_content.json"),
            "Mac 9.2.8 nested newer": mf(proj("n1", [("draft_info.json", T0)], [("draft_info.json", T0 + 9)])) == ("Timelines/TL1/draft_info.json", "draft_info.json", ["draft_info.json"]),
            "Mac nested older": mf(proj("n2", [("draft_info.json", T0 + 9)], [("draft_info.json", T0)]))[0] == "draft_info.json",
            "only nested": mf(proj("n3", [], [("draft_info.json", T0)])) == ("Timelines/TL1/draft_info.json", "draft_info.json", ["draft_info.json"]),
            "Windows nested newer = root": mf(proj("w1", [("draft_content.json", T0)], [("draft_content.json", T0 + 9)]))[0] == "draft_content.json",
            "only .bak / .tmp": mf(proj("x1", [("draft_content.json.bak", T0), ("template-2.tmp", T0), ("crypto_key_store.dat", T0)])) is None,
            "a timeline id that leaves the folder": mf(proj("x2", [("draft_info.json", T0)], main="..")) [0] == "draft_info.json",
        }
        ok(all(res.values()), "the project file: draft_info.json (Mac) / draft_content.json (Windows); both = the one written last (same "
                              "time: draft_content.json); a Mac project's newer Timelines/<main>/draft_info.json; never a .bak / .tmp"
           + (f" {[k for k, v in res.items() if not v]}" if not all(res.values()) else ""))
    finally:
        os.environ.pop(CC.ENV_SYSTEM, None)
        if saved is not None:
            os.environ[CC.ENV_SYSTEM] = saved
        shutil.rmtree(tmp, ignore_errors=True)


def mac_checks(base, target):
    """the member's report: CapCut 9.5 for Mac, its projects draft_info.json only -> "make a project first". On a synthetic CapCut for Mac
    projects folder (draft_info.json, POSIX paths, its list pointing at draft_info.json), as a Mac ($YTA_CAPCUT_SYSTEM=Darwin)"""
    print(f"== CapCut for Mac: a synthetic CapCut 9.5 for Mac projects folder (draft_info.json only), on {target}")
    job = PR.Job(target)
    saved, real_running, real_locate = os.environ.get(CC.ENV_SYSTEM), CC.capcut_running, CC.locate
    os.environ[CC.ENV_SYSTEM] = "Darwin"
    pin = _Inside()
    pin.__enter__()                                  # as a Mac member gets it: the project plays its own copies
    made = []
    try:
        R = make_mac_drafts(os.path.join(base, "mac"))
        tpl_folder = os.path.join(R, "0717")
        th = tree_hash(tpl_folder)
        rows = CC.list_templates(R)
        t = CC.pick_template(R)
        ok(t.name == "My Mac edit" and t.mac and t.main_name == "draft_info.json" and t.main_names == ["draft_info.json"]
           and [os.path.basename(r[0]) for r in rows] == ["0717", "0512", "0901", "1003"] and [r[2] for r in rows] == [True, True, False, False]
           and "no audio" in rows[2][3] and rows[3][3].startswith("locked"),
           "Mac: a draft_info.json-only project IS the format template (the member's 'make a project first' is gone); the encrypted one "
           "(base64) is 'locked', the one without audio says so")
        before = _store(R)
        man = CC.export(target, drafts=R, again=True, quiet=True)
        made.append(man["kit"])
        folder = man["draft_folder"]
        names = sorted(os.path.relpath(os.path.join(dp, f), folder).replace("\\", "/") for dp, _, fs in os.walk(folder) for f in fs)
        raw = open(os.path.join(folder, "draft_info.json"), encoding="utf-8").read()
        d = json.loads(raw)
        tl = f"Timelines/{d['id']}/draft_info.json"
        pj = json.load(open(os.path.join(folder, "Timelines", "project.json"), encoding="utf-8"))
        ok("draft_info.json" in names and tl in names and not any(n.endswith("draft_content.json") for n in names)
           and open(os.path.join(folder, *tl.split("/")), encoding="utf-8").read() == raw and pj["main_timeline_id"] == d["id"]
           and [x["id"] for x in pj["timelines"]] == [d["id"]] and all(f in names for f in CC.COPY_FILES) and "draft_cover.jpg" in names
           and not any(n.endswith((".tmp", ".bak")) or "draft_virtual_store" in n or "crypto_key_store" in n for n in names),
           f"Mac: written in the template's layout - draft_info.json + Timelines/<id>/draft_info.json (+ project.json, the six side files, "
           f"the cover), no draft_content.json ({len(names)} files)")
        ok(tree_hash(tpl_folder) == th and not [e for e in os.listdir(R) if e.startswith(CC.TMP)], "Mac: the template untouched, no temp folder left")
        W = make_drafts(os.path.join(base, "mac_vs_win"))
        mw = CC.export(target, drafts=W, again=True, quiet=True)
        made.append(mw["kit"])
        dw = json.load(open(os.path.join(mw["draft_folder"], "draft_content.json"), encoding="utf-8"))
        sm, sw = _summary(d, man["inside"]), _summary(dw, mw.get("inside"), mw["kit"])     # (as a Mac, that export carries its copies too)
        nseg, nkf = sum(len(x[3]) for x in sm[0]), sum(len(k[1]) for x in sm[0] for s in x[3] for k in s[7])
        ok(sm == sw and nseg > 0 and not os.path.exists(os.path.join(mw["draft_folder"], "draft_info.json")),
           f"Mac: every track, clip, cut, source range, speed, volume, zoom / position and volume keyframe = the Windows export of the same "
           f"video ({nseg} clips, {nkf} keyframes; the Windows one still draft_content.json only)")
        by_id = {x["id"]: (k, x) for k, lst in d["materials"].items() if isinstance(lst, list) for x in lst if isinstance(x, dict) and "id" in x}
        paths = {by_id[s["material_id"]][1]["path"] for x in d["tracks"] for s in x["segments"]}
        bad = _own_copies(man, paths)
        ok(paths and not bad and man["inside"] == CC.fw(os.path.join(folder, *CC.INSIDE)) and CC.fw(man["kit"]) not in raw
           and "/Users/member/" not in raw,
           f"Mac: all {len(paths)} clip / sound paths are the project's OWN copies of the kit's files (<project>/Resources/yta_kit - CapCut "
           "for Mac only reads its own folders), each there with the kit file's size; nothing reads the kit, the template's clip, its "
           "library song or processed files" + (f" {bad[:2]}" if bad else ""))
        meta = json.load(open(os.path.join(folder, "draft_meta_info.json"), encoding="utf-8"))
        rm = _store(R)
        e0 = rm["all_draft_store"][0]
        back = [s for s in list(_strings(d)) + list(_strings(meta)) + list(_strings(pj)) + list(_strings(e0)) if "\\" in s]
        ok(not back, "Mac: no backslash in any path of the project files or its list entry" + (f" {back[:2]}" if back else ""))
        g0 = next(g for g in meta["draft_materials"] if g["type"] == 0)
        ent = {e["file_Path"]: e for e in g0["value"]}
        final_p = man["inside"] + "/" + man["final"]
        ok(set(ent) == paths | {final_p} and not _own_copies(man, [final_p]) and meta["draft_fold_path"] == CC.fw(folder) and meta["draft_root_path"] == CC.fw(R)
           and all(by_id[s["material_id"]][1]["local_material_id"] == ent[by_id[s["material_id"]][1]["path"]]["id"] for x in d["tracks"] for s in x["segments"]),
           f"Mac: draft_meta_info.json's media panel (type 0 - CapCut for Mac checks a clip's file there) lists every file + the finished "
           f"video ({len(ent)}), ids = the materials' local_material_id")
        ok(e0["draft_json_file"] == CC.fw(folder) + "/draft_info.json" and e0["draft_cover"] == CC.fw(folder) + "/draft_cover.jpg"
           and e0["draft_fold_path"] == CC.fw(folder) and e0["draft_root_path"] == CC.fw(R) and e0["draft_id"] == meta["draft_id"] == man["draft_id"]
           and rm["all_draft_store"][1:] == before["all_draft_store"] and rm["draft_ids"] == before["draft_ids"] + 1
           and any(f.startswith("root_meta_info.json.bak_") for f in os.listdir(R)),
           "Mac: root_meta_info.json - the new entry on top points at its draft_info.json, the others unchanged, draft_ids + 1, a backup first")
        rd = open(os.path.join(man["kit"], "READ_ME.txt"), encoding="utf-8").read()
        tt = CC.Template(folder)
        ok(tt.mac and tt.main_name == "draft_info.json" and "CapCut for Mac" in rd and "CapCut 9.6" in rd and "Premiere" not in rd,
           "Mac: the new project reads as a CapCut for Mac project itself; its READ_ME says it follows the member's Mac project format")
        # the same video again / another copy (through the folder the studio finds: here the App Store container, patched)
        m2 = CC.export(target, drafts=R, quiet=True)
        CC.locate = lambda *a, **k: (R, "container")
        try:
            m3 = CC.export(target, again=True, quiet=True)
            c = CC.check()
        finally:
            CC.locate = real_locate
        made.append(m3["kit"])
        f3 = m3["draft_folder"]
        ok(m2.get("existing") and m2["draft_folder"] == folder and m3["name"] == man["name"] + " 2" and os.path.isfile(os.path.join(f3, "draft_info.json"))
           and not os.path.exists(os.path.join(f3, "draft_content.json")) and _store(R)["all_draft_store"][0]["draft_json_file"] == CC.fw(f3) + "/draft_info.json"
           and m3["drafts_from"] == "container" and c["root_from"] == "container" and c["template"] == "My Mac edit" and c["template_file"] == "draft_info.json"
           and (os.path.isfile(os.path.expanduser("~/Movies/CapCut/User Data/Config/globalSetting"))
                or (any("Draft location" in x for x in m3["plain"]) and any("Draft location" in x for x in c["notes"]))),
           f"Mac: the same video again = that project; another copy = \"{m3['name']}\" (draft_info.json too); the container folder and "
           "the Draft-location line in --check and on the page")
        # a Mac project made BEFORE the media_inside fix (its kit.json has no "inside": it reads the kit, every clip red in a sandboxed
        # CapCut) is never "already in CapCut": the next Open in CapCut makes a project that plays
        kj = os.path.join(man["kit"], "kit.json")
        ktxt = open(kj, encoding="utf-8").read()
        CC._write(kj, json.dumps({k: v for k, v in json.loads(ktxt).items() if k != "inside"}, indent=1, ensure_ascii=False))
        try:
            was = next(m for m in CC.kits_of(job) if m["kit"] == man["kit"])
            lt = CC.latest(target, R)
        finally:
            CC._write(kj, ktxt)
        ok(not was["fresh"] and was["exists"] and (lt is None or lt["kit"] != man["kit"])
           and next(m for m in CC.kits_of(job) if m["kit"] == man["kit"])["fresh"],
           "Mac: a project made before the update (it reads the kit) is not 'already in CapCut' - the next click makes one that plays")
        h = tree_hash(R)
        good1, _ = _raises("name_taken", lambda: CC.export(target, "My Mac edit", drafts=R, quiet=True))
        good2, _ = _raises("name_taken", lambda: CC.export(target, "0717", drafts=R, quiet=True))
        ok(good1 and good2 and tree_hash(R) == h, "Mac: an explicit name that is taken (a project's name, or its folder) is refused, nothing written")
        CC.capcut_running = lambda *a, **k: True
        good, msg = _raises("running", lambda: CC.export(target, drafts=R, again=True, quiet=True))
        calls = {"n": 0}

        def late(*a, **k):
            calls["n"] += 1
            return calls["n"] > 1
        CC.capcut_running = late
        kits0 = {k for k in os.listdir(CC.kits_dir(job))}
        good_l, msg_l = _raises("running", lambda: CC.export(target, drafts=R, again=True, quiet=True))
        CC.capcut_running = real_running
        ok(good and "close it" in msg and "Cmd+Q" in msg and "Quit CapCut" in msg and good_l and "Cmd+Q" in msg_l and tree_hash(R) == h
           and {k for k in os.listdir(CC.kits_dir(job))} == kits0,
           f"Mac: CapCut running - refused before anything is built and at the last moment, in Mac words ({msg[:80]}...)")
        good, msg = _raises("locked", lambda: CC.export(target, drafts=R, template="Locked newer", again=True, quiet=True))
        R2 = make_mac_drafts(os.path.join(base, "mac_enc"), kinds=(("a1", "Enc 1", "locked"), ("a2", "Enc 2", "locked")))
        good2, msg2 = _raises("locked", lambda: CC.export(target, drafts=R2, again=True, quiet=True))
        R3 = make_mac_drafts(os.path.join(base, "mac_upd"), kinds=(("e1", "Mine", "ok"), ("e2", "After the update", "locked")))
        good3, msg3 = _raises("locked", lambda: CC.export(target, drafts=R3, again=True, quiet=True))
        ok(good and "encrypt" in msg and good2 and "Premiere" in msg2 and good3 and "After the update" in msg3 and CC.pick_template(R3, "Mine").name == "Mine",
           "Mac: an encrypted draft_info.json (base64 text) is refused - named with --template, only encrypted ones, and the newest one "
           "encrypted (never an older plain one)")
        # a template with BOTH files: the one CapCut wrote last is read, the new project has both
        R4 = make_mac_drafts(os.path.join(base, "mac_both"), kinds=(("b1", "Both files", "ok", ("draft_content.json", "draft_info.json")),))
        bc = os.path.join(R4, "b1", "draft_content.json")
        _strip_audio(bc)
        tb = os.path.getmtime(os.path.join(R4, "b1", "draft_info.json"))
        os.utime(bc, (tb - 600, tb - 600))
        t4 = CC.pick_template(R4)
        m4 = CC.export(target, drafts=R4, again=True, quiet=True)
        made.append(m4["kit"])
        f4 = m4["draft_folder"]
        d4 = json.load(open(os.path.join(f4, "draft_info.json"), encoding="utf-8"))
        fs4 = [os.path.join(f4, n) for n in CC.MAIN_FILES] + [os.path.join(f4, "Timelines", d4["id"], n) for n in CC.MAIN_FILES]
        ok(t4.main_name == "draft_info.json" and t4.main_names == list(CC.MAIN_FILES) and all(os.path.isfile(p) for p in fs4)
           and len({open(p, encoding="utf-8").read() for p in fs4}) == 1 and _summary(d4, m4["inside"]) == sm
           and _store(R4)["all_draft_store"][0]["draft_json_file"] == CC.fw(f4) + "/draft_info.json",
           "a template with BOTH files: the one CapCut wrote last (draft_info.json; the older draft_content.json lacks the song) is read; "
           "the new project has both, identical, at the root and per timeline, its list entry names the template entry's file")
        R5 = make_mac_drafts(os.path.join(base, "mac_both2"), kinds=(("b2", "Both, content newer", "ok", ("draft_content.json", "draft_info.json")),))
        bi = os.path.join(R5, "b2", "draft_info.json")
        _strip_audio(bi)
        os.utime(bi, (tb - 600, tb - 600))
        t5 = CC.pick_template(R5)
        ok(t5.main_name == "draft_content.json" and not t5.mac, "... and the other way round: a newer draft_content.json is read")
        # CapCut for Mac 9.2.8+: the per-timeline copy is what CapCut reads, the root draft_info.json a mirror that can lag behind
        R6 = make_mac_drafts(os.path.join(base, "mac_nested"), kinds=(("n1", "Mirror lags", "ok"),))
        ri = os.path.join(R6, "n1", "draft_info.json")
        _strip_audio(ri)
        os.utime(ri, (tb - 600, tb - 600))
        t6 = CC.pick_template(R6)
        ok(t6.name == "Mirror lags" and os.path.relpath(t6.main_path, os.path.join(R6, "n1")).replace("\\", "/").startswith("Timelines/"),
           "CapCut for Mac 9.2.8+: a newer Timelines/<main>/draft_info.json is read (the root mirror lags behind: no song yet)")
        # a Mac template whose media panel is empty: every file still gets its entry
        R7 = make_mac_drafts(os.path.join(base, "mac_g0"), kinds=(("g1", "No media list", "ok"),))
        mp = os.path.join(R7, "g1", "draft_meta_info.json")
        m7 = json.load(open(mp, encoding="utf-8"))
        m7["draft_materials"] = [g for g in m7["draft_materials"] if g["type"] != 0]
        st7 = os.stat(mp)
        open(mp, "w", encoding="utf-8").write(json.dumps(m7, separators=(",", ":")))
        os.utime(mp, (st7.st_atime, st7.st_mtime))
        x7 = CC.export(target, drafts=R7, again=True, quiet=True)
        made.append(x7["kit"])
        meta7 = json.load(open(os.path.join(x7["draft_folder"], "draft_meta_info.json"), encoding="utf-8"))
        g7 = [g for g in meta7["draft_materials"] if g["type"] == 0]
        d7 = json.load(open(os.path.join(x7["draft_folder"], "draft_info.json"), encoding="utf-8"))
        b7 = {x["id"]: x for k, lst in d7["materials"].items() if k in ("videos", "audios") for x in lst}
        ok(len(g7) == 1 and g7[0]["value"] and all(set(e) == set(CC.MEDIA_ENTRY) for e in g7[0]["value"])
           and {e["id"] for e in g7[0]["value"]} >= {x["local_material_id"] for x in b7.values()},
           f"a Mac template without a media panel group: one is made, every file gets CapCut 9.x's own entry shape ({len(g7[0]['value']) if g7 else 0})")
        r = subprocess.run([sys.executable, "-m", "studio.capcut", "--check", "--drafts", R], capture_output=True, text=True, cwd=ROOT,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"), encoding="utf-8")
        ok(r.returncode == 0 and "format template: My Mac edit (CapCut for Mac's layout: draft_info.json)" in r.stdout
           and "Locked newer  (locked" in r.stdout and "Clip only  (no audio" in r.stdout, "Mac: --check lists the Mac projects, why the others "
                                                                                       "cannot be the template, and the one it uses")
    finally:
        CC.capcut_running, CC.locate = real_running, real_locate
        pin.__exit__()
        if saved is None:
            os.environ.pop(CC.ENV_SYSTEM, None)
        else:
            os.environ[CC.ENV_SYSTEM] = saved
        for k in made:
            shutil.rmtree(k, ignore_errors=True)


def _link_dir(target, link):
    """a folder link (a junction on Windows - no admin rights needed -, a symlink elsewhere): how the App Store build's sandbox
    container holds ~/Movies (its Data/Movies is a link to it)"""
    os.makedirs(os.path.dirname(link), exist_ok=True)
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(target, link)
    else:
        os.symlink(target, link, target_is_directory=True)


def _unlink_dir(link):
    """the link only (never what it points at)"""
    try:
        if os.path.islink(link):
            os.unlink(link)
        elif os.path.isdir(link):
            os.rmdir(link)                               # a junction: rmdir removes the link, not the folder it points at
    except OSError:
        pass


def mac_container_check(base, target):
    """the App Store (sandboxed) CapCut for Mac: its container's Data/Movies is a link to ~/Movies, so the studio finds CapCut's projects
    through ~/Movies while CapCut writes its own paths (the list's root_path, every entry, each draft_meta_info.json) through the
    container. The new project's draft_fold_path / draft_json_file / draft_cover (list) and draft_fold_path (meta) must be spelled the way
    CapCut spells the folder next to them (under its draft_root_path as text), its list entry copied from the TEMPLATE's entry (matched
    through that spelling), the files written through ~/Movies, the container never read (macOS 14+ would ask); Windows: root as before"""
    print(f"== CapCut for Mac (App Store build): CapCut spells its folder through its sandbox container, on {target}")
    saved, made = os.environ.get(CC.ENV_SYSTEM), []
    home = os.path.join(base, "mac_ct", "home")
    link = os.path.join(home, *CC.MAC_CONTAINER[:5])            # ~/Library/Containers/com.lemon.lvoverseas/Data/Movies -> ~/Movies
    os.environ[CC.ENV_SYSTEM] = "Darwin"
    pin = _Inside()
    pin.__enter__()                                  # as a Mac member gets it: the project plays its own copies
    try:
        ud = os.path.join(home, "Movies", "CapCut", "User Data")
        R = make_mac_drafts(os.path.join(ud, "Projects"))
        _link_dir(os.path.join(home, "Movies"), link)
        CR = CC.fw(os.path.join(home, *CC.MAC_CONTAINER, "Projects", "com.lveditor.draft"))     # CapCut's spelling of R
        fr = CC.fw(R)
        rp = os.path.join(R, "root_meta_info.json")
        store = json.load(open(rp, encoding="utf-8"))
        for e in store["all_draft_store"]:
            for k in ("draft_cover", "draft_fold_path", "draft_json_file", "draft_root_path"):
                e[k] = e[k].replace(fr, CR)
            e["yta_probe"] = os.path.basename(e["draft_fold_path"])              # which entry the new one was copied from
        store["root_path"] = CR
        json.dump(store, open(rp, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        for n in os.listdir(R):
            mp = os.path.join(R, n, "draft_meta_info.json")
            if os.path.isfile(mp):
                st0 = os.stat(mp)
                m = json.load(open(mp, encoding="utf-8"))
                m.update(draft_fold_path=m["draft_fold_path"].replace(fr, CR), draft_root_path=m["draft_root_path"].replace(fr, CR))
                open(mp, "w", encoding="utf-8").write(json.dumps(m, ensure_ascii=False, separators=(",", ":")))
                os.utime(mp, (st0.st_atime, st0.st_mtime))
        sim = (CC._mac_user_data(home) == (ud, "default") and os.path.isfile(os.path.join(CR, "root_meta_info.json"))
               and os.path.samefile(CR, R))
        ok(sim, "the simulation: ~/Movies holds CapCut's project list (the studio's folder) and the container path is the same folder")
        before = _store(R)
        tpl = CC.pick_template(R)
        ent0 = next(e for e in before["all_draft_store"] if e["yta_probe"] == "0717")
        seen, real_stat, real_same = [], os.stat, os.path.samefile
        os.stat = lambda p, *a, **k: (seen.append(str(p)), real_stat(p, *a, **k))[1]
        os.path.samefile = lambda a, b: (seen.extend((str(a), str(b))), real_same(a, b))[1]
        try:
            man = CC.export(target, drafts=R, again=True, quiet=True)
        finally:
            os.stat, os.path.samefile = real_stat, real_same
        made.append(man["kit"])
        folder, nmf = man["draft_folder"], os.path.basename(man["draft_folder"])
        rm = _store(R)
        e0 = rm["all_draft_store"][0]
        meta = json.load(open(os.path.join(folder, "draft_meta_info.json"), encoding="utf-8"))
        want = CR + "/" + nmf
        ok(e0["draft_fold_path"] == want and e0["draft_json_file"] == want + "/draft_info.json" and e0["draft_cover"] == want + "/draft_cover.jpg"
           and e0["draft_root_path"] == CR and meta["draft_fold_path"] == want and meta["draft_root_path"] == CR,
           "App Store CapCut for Mac: the new list entry (draft_fold_path / draft_json_file / draft_cover) and draft_meta_info.json "
           "spell the project through CapCut's container path, under its draft_root_path as text, like CapCut's own entries"
           + ("" if e0["draft_fold_path"] == want else f" (got {e0['draft_fold_path']})"))
        ok(e0["yta_probe"] == "0717" and e0["yta_probe"] != before["all_draft_store"][0]["yta_probe"] and ent0["draft_json_file"].startswith(CR + "/")
           and rm["root_path"] == CR and rm["all_draft_store"][1:] == before["all_draft_store"] and rm["draft_ids"] == before["draft_ids"] + 1,
           "... its entry is copied from the TEMPLATE's own entry (matched through CapCut's spelling, not the first one in the list); "
           "the list's root_path and the other entries unchanged, draft_ids + 1")
        ok(os.path.normcase(folder) == os.path.normcase(os.path.join(R, nmf)) and os.path.isfile(os.path.join(folder, "draft_info.json"))
           and os.path.isfile(os.path.join(CR, nmf, "draft_info.json")) and tpl.folder.startswith(R)
           and CC.PR._j(os.path.join(man["kit"], "kit.json"))["draft_folder"] == folder,
           "... the files are written through ~/Movies (the studio's folder; kit.json names it), and CapCut finds them at its own path")
        dj = json.load(open(os.path.join(folder, "draft_info.json"), encoding="utf-8"))
        mp = [x["path"] for k in ("videos", "audios") for x in dj["materials"].get(k, [])]
        ok(mp and man["inside"] == want + "/" + "/".join(CC.INSIDE) and not _own_copies(man, mp)
           and all(os.path.isfile(os.path.join(CR, nmf, *CC.INSIDE, *p[len(man["inside"]) + 1:].split("/"))) for p in mp),
           f"... and each of its {len(mp)} clips / sounds is the project's own copy, spelled through CapCut's container path like the project "
           "itself (copied through ~/Movies, found at CapCut's own path)")
        cont = [p for p in seen if "containers" in p.replace("\\", "/").lower()]
        ok(not cont, "... and the container is never read to decide it (macOS 14+ would ask the member)" + (f" {cont[:2]}" if cont else ""))
        os.environ[CC.ENV_SYSTEM] = "Windows"
        win = CC._capcut_root(R, rm, tpl) == R
        os.environ[CC.ENV_SYSTEM] = "Darwin"
        u = "/Users/m"
        mv = u + "/Movies/CapCut/User Data/Projects/com.lveditor.draft"
        ct = u + "/Library/Containers/com.lemon.lvoverseas/Data/Movies/CapCut/User Data/Projects/com.lveditor.draft"
        res = {
            "container spelling = ~/Movies": CC._mac_same(ct, mv) and CC._mac_same(ct + "/", mv),
            "any case / NFC": CC._mac_same(mv.upper(), mv),
            "another user's container": not CC._mac_same(ct.replace("/Users/m/", "/Users/n/"), mv),
            "another app's container": not CC._mac_same(ct.replace("lvoverseas", "other"), mv),
            "container's own folder vs ~/Movies (a real folder there)": not CC._mac_same(mv, ct),
            "another folder": not CC._mac_same(u + "/Movies/Other", mv),
            "list root_path picked": CC._capcut_root(mv, {"root_path": ct}, None) == ct,
            "same text = root": CC._capcut_root(mv, {"root_path": mv + "/"}, None) == mv,
            "a stale other root skipped": CC._capcut_root(mv, {"root_path": "/Users/old/x", "all_draft_store": [{"draft_root_path": ct}]}, None) == ct,
            "nothing names it = root": CC._capcut_root(mv, {"root_path": "/Users/old/x"}, None) == mv,
        }
        ok(win and all(res.values()), "the spelling rule: CapCut's container path = ~/Movies, nothing else (another user / app, a real folder "
                                      "in the container, a stale root); Windows: root as before"
           + (f" {[k for k, v in res.items() if not v]}" if not all(res.values()) else "") + ("" if win else " (Windows changed)"))
    finally:
        _unlink_dir(link)
        pin.__exit__()
        if saved is None:
            os.environ.pop(CC.ENV_SYSTEM, None)
        else:
            os.environ[CC.ENV_SYSTEM] = saved
        for k in made:
            shutil.rmtree(k, ignore_errors=True)


def synthetic_check(base, root, tpl_hash, tpl_folder):
    """the Premiere selftest's synthetic long-form that still has its source clips (normalised clips, a raw 720p25 clip slowed 2.5x, a
    picture, a card, a template, engine sounds in its build page): the real-clip path in CapCut"""
    import premiere_selftest as PT
    syn = PT.make_synthetic()
    if not syn:
        print("== synthetic long-form: skipped (test-45s-v2-786a is not in projects/)"); return
    print("== synthetic long-form with its source clips")
    try:
        before = _store(root)
        man = CC.export(syn, drafts=root, again=True, quiet=True)
        d, by_id = check_project(man, "synthetic", syn, root, before, tpl_hash, tpl_folder)
        cross_check(d, by_id, man, "synthetic", syn, base)
        v1 = v1_of(d)
        mats = [by_id[x["material_id"]][1] for x in v1]
        plan = json.load(open(os.path.join(PR.PROJ, syn, "plan.json"), encoding="utf-8"))["shots"]
        at = lambda t: next((k for k, x in enumerate(v1) if abs(x["target_timerange"]["start"] - t * US) <= US / 30 + 1), None)
        k1, k4, k5 = at(0.0), at(plan[3]["start"]), at(plan[4]["start"])
        ok(k1 is not None and mats[k1]["path"].endswith("s1.mp4") and v1[k1]["source_timerange"]["start"] == 300000,
           "synthetic: shot 1 = its normalised clip from 0.3 s (source start 300000 us)")
        sp = by_id[next(r for r in v1[k4]["extra_material_refs"] if by_id[r][0] == "speeds")][1]["speed"] if k4 is not None else None
        ok(k4 is not None and mats[k4]["path"].endswith("shot_4.mp4") and abs(v1[k4]["speed"] - 0.4) < 1e-3 and abs(sp - 0.4) < 1e-3
           and abs(v1[k4]["source_timerange"]["duration"] - v1[k4]["target_timerange"]["duration"] * 0.4) <= 2,
           f"synthetic: shot 4 = the raw 720p clip slowed 2.5x (segment speed {k4 is not None and v1[k4]['speed']}, its speed material {sp})")
        ok(k5 is not None and mats[k5]["type"] == "photo" and mats[k5]["duration"] == CC.PHOTO_US and mats[k5]["path"].endswith("shot_5.jpg"),
           "synthetic: shot 5 = the picture (a CapCut photo, 3 h long)")
        kf = [kl["property_type"] for kl in v1[k1].get("common_keyframes") or []] if k1 is not None else []
        sx = next((kl for kl in v1[k1].get("common_keyframes") or [] if kl["property_type"] == "KFTypeScaleX"), None) if k1 is not None else None
        ok("KFTypeScaleX" in kf and "KFTypeScaleY" in kf and sx and abs(sx["keyframe_list"][0]["values"][0] - 1.04) < 0.01
           and all(1.035 < k["values"][0] < 1.41 for k in sx["keyframe_list"]) and sx["keyframe_list"][0]["time_offset"] == 0,
           f"synthetic: shot 1 carries the renderer's jump-cut zoom as Scale keyframes ({len(sx['keyframe_list']) if sx else 0} keys, from 1.04)")
        fx = [x for t in d["tracks"] if t["type"] == "audio" for x in t["segments"]
              if any(abs(x["target_timerange"]["start"] - v * US) <= US / 60 + 1 for v in (6.15, 16.7))]
        ok(len(fx) == 2, "synthetic: the build page's two engine sounds at 6.15 s and 16.7 s on the effects tracks (on their frame)")
        names = [t["name"] for t in d["tracks"] if t["type"] == "audio"]
        ok(names[0] == "A1 Voice" and names[-1].endswith("Finished sound (muted)"), f"synthetic: A1 = the voice, the finished sound last and muted ({names})")
        shutil.rmtree(man["kit"], ignore_errors=True)
    finally:
        shutil.rmtree(os.path.join(PR.PROJ, syn), ignore_errors=True)


def real_template_check(base, target, tmp):
    """the member's REAL CapCut projects (when CapCut is on this PC): each usable one (max 3) is COPIED - its project files only, read
    only - into a temp CapCut folder and used as the template; CapCut's own folder is never written (checked)"""
    real = CC.drafts_root()
    if not real or not os.path.isdir(real) or os.environ.get(CC.ENV_DRAFTS):
        print("== real CapCut projects as templates: skipped (no CapCut projects folder on this PC)"); return
    rows = [r for r in CC.list_templates(real) if r[2]][:3]
    if not rows:
        print("== real CapCut projects as templates: skipped (no usable CapCut project)"); return
    files = lambda d: {os.path.relpath(os.path.join(dp, f), real): os.path.getmtime(os.path.join(dp, f)) for dp, _, fs in os.walk(d) for f in fs}
    snap = files(real)
    for k, (src, _, _, _) in enumerate(rows):
        tpl = CC.Template(src)
        print(f"== a REAL CapCut project as the template: \"{tpl.name}\" (CapCut {tpl.last_app or '?'}, format {tpl.version}) - copied, read only")
        root = os.path.join(base, f"real{k}", "com.lveditor.draft")
        dst = os.path.join(root, os.path.basename(src))
        os.makedirs(os.path.join(dst, "Timelines"))
        for f in ("draft_content.json", "draft_meta_info.json", "draft_cover.jpg") + CC.COPY_FILES + (os.path.join("Timelines", "project.json"),):
            if os.path.isfile(os.path.join(src, f)):
                shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
        if os.path.isfile(os.path.join(real, "root_meta_info.json")):
            shutil.copy2(os.path.join(real, "root_meta_info.json"), os.path.join(root, "root_meta_info.json"))
        before, th = _store(root), tree_hash(dst)
        man = CC.export(target, drafts=root, template=os.path.basename(src), again=True, quiet=True)
        lab = f"real template {k + 1}"
        d, by_id = check_project(man, lab, target, root, before, th, dst)
        cross_check(d, by_id, man, lab, target, tmp)
        tc = json.load(open(os.path.join(dst, "draft_content.json"), encoding="utf-8-sig"))
        tv, ta = tpl.vseg, tpl.aseg
        vs = [s for t in d["tracks"] if t["type"] == "video" for s in t["segments"]]
        au = [s for t in d["tracks"] if t["type"] == "audio" for s in t["segments"]]
        ok(set(d) == set(tc) and all(set(s) == set(tv) for s in vs) and all(set(s) == set(ta) for s in au)
           and all(set(by_id[s["material_id"]][1]) >= set(tpl.vmat) for s in vs) and all(set(by_id[s["material_id"]][1]) >= set(tpl.amat) for s in au),
           f"{lab}: the project has exactly the real CapCut file's fields (top level, every clip, every material)")
        meta = json.load(open(os.path.join(man["draft_folder"], "draft_meta_info.json"), encoding="utf-8"))
        ok(set(meta) == set(tpl.meta), f"{lab}: draft_meta_info.json has exactly the real one's fields")
        shutil.rmtree(man["kit"], ignore_errors=True)
    ok(files(real) == snap, f"CapCut's own projects folder on this PC was only read: {len(snap)} files, none changed, none added")


def loud_check(base):
    """premiere.loud_copies (CapCut and Premiere): a level above +11.9 dB gets a pre-gained copy - always a .wav, whatever the source
    (a member's own quiet .mp3 voice-over, a clip's sound as .m4a: PCM cannot go into those), its keyframes moved with it"""
    print("== louder copies (+12 dB and up)")
    kit = os.path.join(base, "loudkit"); os.makedirs(os.path.join(kit, "audio"))
    _ff("-f", "lavfi", "-i", "sine=f=440:d=1", "-c:a", "libmp3lame", "-q:a", "4", os.path.join(kit, "audio", "voice.mp3"))
    _ff("-f", "lavfi", "-i", "sine=f=330:d=1", "-c:a", "aac", "-b:a", "128k", os.path.join(kit, "audio", "sound-of-final.m4a"))
    M = PR.Media(kit, big=None)
    alanes = [{"name": "Voice", "clips": [{"file": "audio/voice.mp3", "db": 13.2, "keys": [(0.0, 13.2), (0.5, 10.0), (0.9, "off")]}]},
              {"name": "Clip sound", "clips": [{"file": "audio/sound-of-final.m4a", "db": 14.0, "keys": []}]}]
    loud = PR.loud_copies(kit, alanes, M)
    c1, c2 = alanes[0]["clips"][0], alanes[1]["clips"][0]

    def mean(p):
        r = subprocess.run(["ffmpeg", "-v", "info", "-i", p, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True, errors="replace")
        m = re.search(r"mean_volume: (-?[\d.]+) dB", r.stderr)
        return float(m.group(1)) if m else None
    g1 = mean(os.path.join(kit, *c1["file"].split("/"))) - mean(os.path.join(kit, "audio", "voice.mp3"))
    g2 = mean(os.path.join(kit, *c2["file"].split("/"))) - mean(os.path.join(kit, "audio", "sound-of-final.m4a"))
    ok(loud == [c1["file"], c2["file"]] and all(f.endswith(".wav") and (PR.probe(os.path.join(kit, *f.split("/"))) or {}).get("a") for f in loud)
       and c1["db"] == c2["db"] == 6.0 and [t for t, _ in c1["keys"]] == [0.0, 0.5, 0.9] and abs(c1["keys"][0][1] - 6.0) < 1e-6
       and abs(c1["keys"][1][1] - 2.8) < 1e-6 and c1["keys"][2][1] == "off" and abs(g1 - 7.2) < 0.3 and abs(g2 - 8.0) < 0.3,
       f"an .mp3 voice at +13.2 dB and an .m4a clip sound at +14 dB: pre-gained .wav copies ({', '.join(loud)}: +{g1:.1f} / +{g2:.1f} dB), "
       "level +6 dB, keyframes moved with them")
    try:
        PR.loud_copies(kit, [{"name": "x", "clips": [{"file": "audio/not-here.mp3", "db": 13.0, "keys": []}]}], M)
        err = None
    except Exception as e:                           # noqa: BLE001
        err = e
    ok(isinstance(err, PR.ExportError) and "louder copy" in str(err), "a louder copy that cannot be made: an ExportError in plain words (never a crash)")


def free_space_check(base):
    print("== free_space.py and the CapCut kits")
    import free_space as FS
    root = os.path.join(base, "fs_drafts"); os.makedirs(os.path.join(root, "Alive"))
    d = os.path.join(base, "fs_proj")
    cdir = os.path.join(d, "out", "capcut")
    now = time.time()

    def kit(n, state, draft, age=7200, droot=root):
        k = os.path.join(cdir, n); os.makedirs(os.path.join(k, "media"))
        open(os.path.join(k, "media", "clip.mp4"), "wb").write(b"x" * 1000)
        p = os.path.join(k, "kit.json")
        json.dump({"state": state, "draft_folder": draft, "drafts_root": droot}, open(p, "w"))
        os.utime(p, (now - age, now - age))
        return k
    alive = kit("alive", "done", os.path.join(root, "Alive"))
    gone = kit("gone", "done", os.path.join(root, "Deleted in CapCut"))
    pend = kit("pending", "pending", os.path.join(root, "x"))
    fresh = kit("pending_fresh", "pending", os.path.join(root, "y"), age=60)
    other = kit("no_root", "done", os.path.join(base, "other_drive", "P"), droot=os.path.join(base, "other_drive"))
    shutil.rmtree(os.path.join(base, "other_drive"), ignore_errors=True)
    os.makedirs(os.path.join(cdir, "members_own")); open(os.path.join(cdir, "members_own", "a.mp4"), "wb").write(b"1")
    open(os.path.join(cdir, "2_picture_only_no_sound.mp4"), "wb").write(b"1")          # a make_capcut.py kit sits in out/capcut itself
    open(os.path.join(d, "out", "final.mp4"), "wb").write(b"f")
    renamed = kit("renamed", "done", os.path.join(root, "Old name"))
    binned = kit("binned", "done", os.path.join(root, "In the bin"))
    locked = kit("locked_root", "done", os.path.join(base, "fs_locked", "P"), droot=os.path.join(base, "fs_locked"))
    for folder, uses in ((os.path.join(root, "New name"), renamed), (os.path.join(root, ".recycle_bin", "In the bin"), binned)):
        os.makedirs(folder)                                  # CapCut renamed the project's folder / moved it to its recycle bin
        json.dump({"materials": {"videos": [{"path": CC.fw(os.path.join(uses, "media", "clip.mp4"))}]}}, open(os.path.join(folder, "draft_content.json"), "w"))
    os.makedirs(os.path.join(base, "fs_locked", "Enc")); open(os.path.join(base, "fs_locked", "Enc", "draft_content.json"), "wb").write(os.urandom(200))
    old = os.path.join(base, "fs_old_default"); os.makedirs(old)          # the member moved CapCut's Draft location: the kit was made
    moved = kit("moved", "done", os.path.join(old, "Moved"), droot=old)    # for the old folder, its project now lives in the new one
    os.makedirs(os.path.join(root, "Moved"))
    json.dump({"materials": {"videos": [{"path": CC.fw(os.path.join(moved, "media", "clip.mp4"))}]}}, open(os.path.join(root, "Moved", "draft_content.json"), "w"))
    lost = kit("old_root_unknown", "done", os.path.join(old, "Somewhere"), droot=old)
    mac_ren = kit("mac_renamed", "done", os.path.join(root, "Old Mac name"))       # CapCut for Mac: draft_info.json, no draft_content.json
    mac_tl = kit("mac_timeline", "done", os.path.join(root, "Old Mac name 2"))     # Mac 9.2.8+: only the per-timeline copy names the kit
    os.makedirs(os.path.join(root, "New Mac name", "Timelines", "T1"))
    json.dump({"materials": {"videos": [{"path": CC.fw(os.path.join(mac_ren, "media", "clip.mp4"))}]}}, open(os.path.join(root, "New Mac name", "draft_info.json"), "w"))
    os.makedirs(os.path.join(root, "New Mac name 2", "Timelines", "T1"))
    json.dump({"materials": {"videos": []}}, open(os.path.join(root, "New Mac name 2", "draft_info.json"), "w"))
    json.dump({"materials": {"videos": [{"path": CC.fw(os.path.join(mac_tl, "media", "clip.mp4"))}]}},
              open(os.path.join(root, "New Mac name 2", "Timelines", "T1", "draft_info.json"), "w"))
    saved = os.environ.get(CC.ENV_DRAFTS)

    def plan_with(cur):                                  # free_space asks studio/capcut.py which folder CapCut uses now
        os.environ[CC.ENV_DRAFTS] = cur
        try:
            return FS.plan(d, now)
        finally:
            if saved is None:
                os.environ.pop(CC.ENV_DRAFTS, None)
            else:
                os.environ[CC.ENV_DRAFTS] = saved
    paths = plan_with(root)
    ok(moved not in paths and lost not in paths,
       "free_space keeps a kit made for a projects folder CapCut no longer uses (its Draft location moved: the project may live on elsewhere)")
    ok(locked not in plan_with(os.path.join(base, "fs_locked")), "free_space keeps every kit when a project in CapCut's folder cannot be read (encrypted)")
    ok(alive not in paths and fresh not in paths and other not in paths and not any("members_own" in p or "2_picture" in p for p in paths),
       "free_space never deletes a kit whose CapCut project exists, a kit being made, one whose CapCut folder is not there, or files it did not make")
    ok(renamed not in paths and binned not in paths and locked not in paths,
       "free_space keeps a kit a renamed project or one in CapCut's recycle bin still reads, and every kit when a project cannot be read")
    ok(gone in paths and pend in paths and os.path.join(d, "out", "final.mp4") not in paths,
       "free_space deletes an unfinished kit and one whose CapCut project was deleted (and keeps the final video)")
    ok(mac_ren not in paths and mac_tl not in paths, "free_space keeps a kit a renamed CapCut for Mac project reads (draft_info.json, also "
                                                     "only its per-timeline copy)")
    open(os.path.join(cdir, "_build.lock"), "w").write("1")
    ok(not [p for p in plan_with(root) if p.startswith(cdir)], "free_space leaves out/capcut alone while a CapCut project is being made")


def api_check(base, target):
    print(f"== the page's routes (My videos -> Open in CapCut) on {target}")
    os.environ["YTA_NO_AUTOPILOT"] = "1"
    from flask import Flask
    from app import capcut_api
    root = make_drafts(os.path.join(base, "api"))
    os.environ[CC.ENV_DRAFTS] = root
    real = CC.capcut_running
    CC.capcut_running = lambda: False
    try:
        app = Flask(__name__)
        app.register_blueprint(capcut_api.bp)
        c = app.test_client()
        video = PR.Job(target).rel
        r = c.get("/api/capcut", query_string={"video": video})
        ok(r.status_code == 200 and r.json["state"] == "none", f"API: GET before = nothing made yet ({r.json})")
        r = c.post("/api/capcut", json={"video": video})
        ok(r.status_code == 200 and r.json["state"] in ("building", "ready"), f"API: POST starts it ({r.json.get('state')})")
        t0, seen = time.time(), set()
        while time.time() - t0 < 300:
            st = c.get("/api/capcut", query_string={"video": video}).json
            seen.add(st.get("detail") or st["state"])
            if st["state"] in ("ready", "error"):
                break
            time.sleep(0.3)
        ok(st["state"] == "ready" and st["name"] and not st["existing"], f"API: ready in {time.time() - t0:.1f} s ({len(seen)} progress steps): "
                                                                          f"CapCut -> Projects -> \"{st.get('name')}\"" + ("" if st["state"] == "ready" else f" {st}"))
        n0 = len(_store(root)["all_draft_store"])
        r = c.post("/api/capcut", json={"video": video})
        ok(r.json["state"] == "ready" and r.json["existing"] and len(_store(root)["all_draft_store"]) == n0,
           "API: a second click shows the same project (no second copy)")
        r = c.post("/api/capcut", json={"video": video, "again": True})
        while r.json["state"] == "building":
            time.sleep(0.3); r = c.get("/api/capcut", query_string={"video": video})
        ok(r.json["state"] == "ready" and r.json["name"] == st["name"] + " 2" and len(_store(root)["all_draft_store"]) == n0 + 1,
           f"API: 'Make another copy' makes \"{r.json.get('name')}\"")
        CC.capcut_running = lambda: True
        r = c.post("/api/capcut", json={"video": video, "again": True})
        ok(r.json["state"] == "error" and r.json["code"] == "running" and "close it" in r.json["error"], f"API: CapCut open -> at once, in plain words ({r.json['error'][:60]}...)")
        CC.capcut_running = lambda: False
        for bad in ("../../yta-license.key", "../x.mp4", video.split("/")[0] + "/out/nothere.mp4", "C:/Windows/notepad.mp4", "//evil-host/share/x.mp4",
                    video.split("/")[0] + "/ref/ref.mp4"):
            r1 = c.get("/api/capcut", query_string={"video": bad})
            r2 = c.post("/api/capcut", json={"video": bad})
            r3 = c.post("/api/capcut/show", json={"video": bad})
            ok(r1.status_code == 400 and r2.status_code == 400 and r3.status_code in (400, 404), f"API: refused {bad!r}")
    finally:
        CC.capcut_running = real
        os.environ.pop(CC.ENV_DRAFTS, None)


def fast_checks(base):
    """Fast export to CapCut (studio/capcut.py export_model + studio/fastexport.py readme_capcut): a synthetic Fast export model - no
    finished video; V1 a clean clip, V2 a light leak (Screen, fading in and out), V3 a ProRes 4444 graphic + a still PNG, V4 the vignette,
    A1 the mastered mix, a muted stem - goes into the synthetic CapCut 9.6 projects folder. Nothing is rendered."""
    print("== Fast export to CapCut (no finished video): Screen blend, opacity keyframes, V1-V4, the mastered mix")
    from studio import fastexport as FE
    from studio import sounddesign as S
    root = make_drafts(os.path.join(base, "fast"))
    tpl_folder = os.path.join(root, "0717")
    tpl_hash = tree_hash(tpl_folder)
    src = os.path.join(base, "fast_src")
    os.makedirs(src)
    m = lambda n: os.path.join(src, n)
    _ff("-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=4", "-c:v", "libx264", "-pix_fmt", "yuv420p", m("s1_clip.mp4"))
    _ff("-f", "lavfi", "-i", "color=c=orange:s=1920x1080:r=30:d=1", "-c:v", "libx264", "-pix_fmt", "yuv420p", m("burn-01.mp4"))
    _ff("-f", "lavfi", "-i", "color=c=black@0.0:s=1920x1080:r=30:d=1,format=rgba",
        "-vf", "geq=r=255:g=255:b=255:a='if(between(X,100,700)*between(Y,100,300),255,if(between(X,100,700)*between(Y,400,500),128,0))'",
        "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16", m("gfx_0001.mov"))
    _ff("-f", "lavfi", "-i", "color=c=black@0.0:s=1920x1080:d=1,format=rgba", "-vf", "geq=r=255:g=0:b=0:a='if(lt(X,400),200,0)'",
        "-frames:v", "1", m("gfx_still.png"))
    _ff("-f", "lavfi", "-i", "color=c=black:s=1920x1080:d=1,format=rgba", "-vf", "geq=r=0:g=0:b=0:a='if(lt(hypot(X-960,Y-540),700),0,160)'",
        "-frames:v", "1", m("vignette.png"))
    _ff("-f", "lavfi", "-i", "sine=f=330:d=4", "-ar", "48000", "-ac", "2", m("mastered.wav"))
    _ff("-f", "lavfi", "-i", "sine=f=220:d=4", "-ar", "48000", "-ac", "2", m("stem_voice.wav"))
    jd = os.path.join(base, "fast_project")

    class Job:                                       # fastexport.FastJob's face: no finished video
        slug = sslug = "_ccst_fast"
        rel, title, clip, video = "_ccst_fast/out/fast", "Fast unit test", None, None
        P = staticmethod(lambda *a: os.path.join(jd, *a))

    class Ctx:
        job, w, h, fps, dur, fdur = Job(), 1920, 1080, 30, 4.0, 4.0
        words, plain, notes, engine, v1_kind, sd, missing_sfx, master, gain, sfx_gain = [], [], [], "long-form", "clean", False, [], None, 0.0, 0.0
        final = m("mastered.wav")                    # FastCtx: the sound pass's master stands in for the finished video
    Ctx.S = S                                        # (a class body cannot see this function's names)
    vtracks = [{"name": "Footage", "clips": [PR.vclip(m("s1_clip.mp4"), 0.0, 4.0, 0.0, scale=100.0)]},
               {"name": "Light leaks", "clips": [PR.vclip(m("burn-01.mp4"), 1.0, 2.0, 0.0, blend="screen", okeys=[(1.0, 0.0), (1.5, 100.0), (2.0, 0.0)])]},
               {"name": "Graphics", "clips": [PR.vclip(m("gfx_0001.mov"), 0.5, 1.5, 0.0, "graphics", alpha=True, scale=100.0),
                                              PR.vclip(m("gfx_still.png"), 2.0, 3.0, 0.0, "graphics (still)", still=True, alpha=True, scale=100.0)]},
               {"name": "Vignette", "clips": [PR.vclip(m("vignette.png"), 0.0, 4.0, 0.0, "vignette", still=True, alpha=True, scale=100.0)]}]
    alanes = [{"name": "Mastered mix", "clips": [PR.aclip(m("mastered.wav"), 0.0, 4.0, 0.0, enabled=True, name="mastered mix")]},
              {"name": "Voice (switched off - the mastered mix holds it)", "clips": [PR.aclip(m("stem_voice.wav"), 0.0, 4.0, 0.0, enabled=False)]}]
    before = _store(root)
    man = CC.export_model(Job(), Ctx(), vtracks, alanes, [], list(FE.CAPCUT_LABELS), lambda *a: FE.readme_capcut(*a, plan={}, stats={}),
                          kit_info={"kind": "fast", "slug": Job.slug}, drafts=root, default_name="Fast unit test (fast)", quiet=True)
    folder = man["draft_folder"]
    d = CC._read_json(os.path.join(folder, "draft_content.json"))
    by_id = {x["id"]: (k, x) for k, lst in d["materials"].items() if isinstance(lst, list) for x in lst if isinstance(x, dict) and "id" in x}
    vt = [t for t in d["tracks"] if t["type"] == "video" and t.get("segments")]
    at = [t for t in d["tracks"] if t["type"] == "audio" and t.get("segments")]
    ok(os.path.dirname(folder) == root and man["name"] == "Fast unit test (fast)" and tree_hash(tpl_folder) == tpl_hash
       and _store(root)["all_draft_store"][0]["draft_name"] == man["name"] and len(_store(root)["all_draft_store"]) == len(before["all_draft_store"]) + 1,
       "Fast export: a new project on top of CapCut's list, the template untouched")
    ok([t["name"] for t in vt] == list(FE.CAPCUT_LABELS) and [len(t["segments"]) for t in vt] == [1, 1, 2, 1],
       f"Fast export: V1-V4 named for CapCut ({[t['name'] for t in vt]})")
    mats = lambda s: by_id[s["material_id"]][1]
    leak = vt[1]["segments"][0]
    fx = [by_id[r][1] for r in leak["extra_material_refs"] if by_id.get(r, ("",))[0] == "effects"]
    ok(len(fx) == 1 and fx[0]["type"] == "mix_mode" and fx[0]["effect_id"] == CC.SCREEN_EFFECT_ID and fx[0]["resource_id"] == CC.SCREEN_RESOURCE_ID
       and not any(by_id.get(r, ("",))[0] == "effects" for t in (vt[0], vt[2], vt[3]) for s in t["segments"] for r in s["extra_material_refs"]),
       "V2: the light leak has CapCut's Screen blend (mix_mode 871339 / 6758325170760323597, as CapCut 9.6 saves it) - no other clip has a blend")
    akf = [k for k in leak.get("common_keyframes") or [] if k["property_type"] == "KFTypeAlpha"]
    ok(akf and [(r["time_offset"], r["values"]) for r in akf[0]["keyframe_list"]] == [(0, [0.0]), (500000, [1.0]), (1000000, [0.0])]
       and leak["clip"]["alpha"] == 0.0 and all(s["clip"]["alpha"] == 1.0 for t in (vt[0], vt[2], vt[3]) for s in t["segments"]),
       "V2: its fade = Opacity keyframes (0 -> 1 -> 0, offsets in the clip) and the clip starts at its first value; every other clip opaque")
    v3 = [mats(s) for s in vt[2]["segments"]]
    ok([os.path.splitext(x["path"])[1] for x in v3] == [".mov", ".png"] and v3[0]["type"] == "video" and v3[1]["type"] == "photo"
       and mats(vt[3]["segments"][0])["type"] == "photo",
       "V3 = the ProRes 4444 piece + a still picture, V4 = the vignette picture")
    kit = man["kit"]
    paths = [x["path"] for k, x in by_id.values() if k in ("videos", "audios")]
    vpaths = [x["path"] for k, x in by_id.values() if k == "videos"]
    ok(paths and all(os.path.isfile(p) and os.path.normcase(os.path.abspath(p)).startswith(os.path.normcase(os.path.abspath(kit))) for p in paths)
       and len(vpaths) == 5 and not any("mastered" in os.path.basename(p) for p in vpaths),
       f"every file the project reads is in its kit ({len(paths)}), no finished video among the video clips")
    vols = [[s["volume"] for s in t["segments"]] for t in at]
    ok(len(at) == 2 and vols[0][0] > 0.9 and vols[1] == [0.0] and all(s["volume"] == 0.0 for t in vt for s in t["segments"]),
       "A1 = the mastered mix (on), the stem under it muted, every video clip muted")
    meta = CC._read_json(os.path.join(folder, "draft_meta_info.json"))
    panel = [e for g in meta.get("draft_materials") or [] if g.get("type") == 0 for e in g.get("value") or []]
    ok(len(panel) == len({p for p in paths}) and os.path.isfile(os.path.join(folder, CC._cover_name(CC.Template(tpl_folder)))),
       "the media panel lists the project's files (no finished video to compare with), a cover from V1's first clip")
    km = PR._j(os.path.join(kit, "kit.json")) or {}
    rd = open(os.path.join(kit, "READ_ME.txt"), encoding="utf-8").read()
    ok(km.get("state") == "done" and km.get("kind") == "fast" and km.get("video") == Job.rel and km.get("final") is None
       and kit.startswith(Job.P("out", "capcut"))
       and all(x in rd for x in ("(Fast export)", "Export (top right)", "ALREADY MASTERED", "Screen", "V2  Light leaks", "captions.srt")),
       "the kit (out/capcut/<name>/: free_space keeps it while the project exists): kit.json kind fast, READ_ME how to export from CapCut")
    t2 = CC.Template(tpl_folder)                     # a CapCut format without keyframes: the leak shows at its fullest, never at 0
    t2.has_kf = False
    burn = next(x["path"] for k, x in by_id.values() if k == "videos" and "burn" in os.path.basename(x["path"]))
    s_nokf = CC.Draft(t2, kit, 1920, 1080, 30).video_seg(dict(vtracks[1]["clips"][0], file=os.path.relpath(burn, kit).replace("\\", "/")))
    ok(s_nokf["clip"]["alpha"] == 1.0 and not s_nokf.get("common_keyframes"),
       "a template without keyframes: the fading leak keeps its full opacity (not its first value 0 - an invisible leak)")
    m2 = CC.export_model(Job(), Ctx(), vtracks, alanes, [], list(FE.CAPCUT_LABELS), lambda *a: FE.readme_capcut(*a), drafts=root,
                         default_name="Fast unit test (fast)", quiet=True)
    ok(m2["name"] == "Fast unit test (fast) 2" and m2["kit"] != kit, "a 2nd Fast export to CapCut = \"<title> (fast) 2\" with its own kit")
    real = CC.capcut_running
    CC.capcut_running = lambda: True
    try:
        r1 = _raises("running", lambda: CC.preflight(root))
        r2 = _raises("running", lambda: CC.export_model(Job(), Ctx(), vtracks, alanes, [], list(FE.CAPCUT_LABELS), FE.readme_capcut, drafts=root,
                                                        quiet=True))
    finally:
        CC.capcut_running = real
    r3 = _raises("no_capcut", lambda: CC.preflight(os.path.join(base, "no_capcut_here")))
    ok(r1[0] and r2[0] and r3[0] and len(_store(root)["all_draft_store"]) == len(before["all_draft_store"]) + 2,
       f"CapCut open / not found: refused in plain words before anything is written ({r1[1][:60]} | {r3[1][:60]})")


def fast_mac_checks(base):
    """a member's report (2026-11-08): a Fast export to CapCut on a Mac, the studio in ~/Documents -> every clip 'File not accessible'
    (CapCut for Mac from the App Store is sandboxed: it reads only its own folders). As a Mac: the project plays its OWN copies of the
    kit's files (<project>/Resources/yta_kit, spelled as CapCut spells its projects folder), the READ_ME / note say so, the project is
    still recognised as the studio's own (never the format template), a disk that cannot hold real copies refuses before anything is
    written, a drive that cannot link copies the file"""
    print("== Fast export to CapCut on a Mac (the studio in ~/Documents): the project carries its own copies of the clips")
    from studio import fastexport as FE
    from studio import sounddesign as S
    home = os.path.join(base, "mac_fast", "Users", "member")
    jd = os.path.join(home, "Documents", "the reaper", "projects", "_ccst_macfast")
    src = os.path.join(jd, "src")
    os.makedirs(src)
    m = lambda n: os.path.join(src, n)
    _ff("-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=2", "-c:v", "libx264", "-pix_fmt", "yuv420p", m("s1 clip.mp4"))
    _ff("-f", "lavfi", "-i", "color=c=black:s=1920x1080:d=1,format=rgba", "-vf", "geq=r=0:g=0:b=0:a='if(lt(X,400),160,0)'", "-frames:v", "1", m("vig.png"))
    _ff("-f", "lavfi", "-i", "sine=f=330:d=2", "-ar", "48000", "-ac", "2", m("fast_master.wav"))
    _ff("-f", "lavfi", "-i", "sine=f=220:d=2", "-ar", "48000", "-ac", "2", m("voice.mp3"))

    class Job:
        slug = sslug = "_ccst_macfast"
        rel, title, clip, video = "_ccst_macfast/out/fast", "Mac fast test", None, None
        P = staticmethod(lambda *a: os.path.join(jd, *a))

    class Ctx:
        job, w, h, fps, dur, fdur = Job(), 1920, 1080, 30, 2.0, 2.0
        words, plain, notes, engine, v1_kind, sd, missing_sfx, master, gain, sfx_gain = [], [], [], "long-form", "clean", False, [], None, 0.0, 0.0
        final = m("fast_master.wav")
    Ctx.S = S                                        # (a class body cannot see this function's names)
    vtracks = [{"name": "Footage", "clips": [PR.vclip(m("s1 clip.mp4"), 0.0, 2.0, 0.0, scale=100.0)]}, {"name": "Light leaks", "clips": []},
               {"name": "Graphics", "clips": []},
               {"name": "Vignette", "clips": [PR.vclip(m("vig.png"), 0.0, 2.0, 0.0, "vignette", still=True, alpha=True, scale=100.0)]}]
    alanes = [{"name": "Mastered mix", "clips": [PR.aclip(m("fast_master.wav"), 0.0, 2.0, 0.0, enabled=True, name="mastered mix")]},
              {"name": "Voice", "clips": [PR.aclip(m("voice.mp3"), 0.0, 2.0, 0.0, enabled=False)]}]
    saved = os.environ.get(CC.ENV_SYSTEM)
    os.environ[CC.ENV_SYSTEM] = "Darwin"
    pin = _Inside()
    pin.__enter__()
    try:
        R = make_mac_drafts(os.path.join(home, "Movies", "CapCut", "User Data", "Projects"))
        go = lambda **k: CC.export_model(Job(), Ctx(), vtracks, alanes, [], list(FE.CAPCUT_LABELS), lambda *a: FE.readme_capcut(*a, plan={}, stats={}),
                                         kit_info={"kind": "fast", "slug": Job.slug}, drafts=R, default_name="Mac fast test (fast)", quiet=True, **k)
        before = _store(R)
        man = go()
        folder, kit = man["draft_folder"], man["kit"]
        d = json.load(open(os.path.join(folder, "draft_info.json"), encoding="utf-8"))
        meta = json.load(open(os.path.join(folder, "draft_meta_info.json"), encoding="utf-8"))
        paths = [x["path"] for k in ("videos", "audios") for x in d["materials"].get(k, [])]
        panel = [e["file_Path"] for g in meta["draft_materials"] if g.get("type") == 0 for e in g.get("value") or []]
        texts = [open(os.path.join(dp, f), encoding="utf-8").read() for dp, _, fs in os.walk(folder) for f in fs if f.endswith(".json")]
        bad = _own_copies(man, paths + panel)
        ok(paths and set(panel) == set(paths) and not bad and man["inside"] == CC.fw(os.path.join(folder, *CC.INSIDE))
           and not any(CC.fw(kit) in t or CC.fw(jd) in t for t in texts),
           f"Mac: the {len(paths)} clips / sounds and the media panel name the project's OWN copies (Resources/yta_kit, there, the kit "
           "files' sizes) - no project file names the studio folder in ~/Documents" + (f" {bad[:2]}" if bad else ""))
        same = sys.platform == "darwin" or all(os.path.samefile(os.path.join(folder, *CC.INSIDE, *r.split("/")), os.path.join(kit, *r.split("/")))
                                               for r in man["files"])
        ok(same, "... at no extra disk on the same drive (an APFS clone on a Mac, a hard link here)")
        rd = open(os.path.join(kit, "READ_ME.txt"), encoding="utf-8").read()
        ok("carries its own copy of every clip" in rd and "keep it where it is" not in rd and "Link media" not in rd
           and any("only reads its own folders" in x for x in man["plain"]) and not any("Documents" in x for x in man["plain"]),
           "Mac: the READ_ME and the page's yellow line say the project carries its own copies (no 'keep this folder' / Link media advice)")
        ok(CC.Template(folder).ours and CC.pick_template(R).name == "My Mac edit",
           "Mac: a project of ours that plays its own copies is still the studio's own - the member's project stays the format template")
        # a disk that cannot hold real copies (the studio on another drive than CapCut's projects): refused before anything is written
        h, kits0 = tree_hash(R), set(os.listdir(CC.kits_dir(Job())))
        real_link, real_du = CC._can_link, CC.shutil.disk_usage
        in_r = lambda p: os.path.normcase(os.path.abspath(p)).startswith(os.path.normcase(os.path.abspath(R)) + os.sep)
        CC._can_link = lambda folder: False if in_r(folder) else real_link(folder)                 # (only CapCut's drive: the kit is fine)
        CC.shutil.disk_usage = lambda p: type("U", (), {"free": 10 * 2**20})() if in_r(p) else real_du(p)
        try:
            good, msg = _raises("disk", go)
        finally:
            CC._can_link, CC.shutil.disk_usage = real_link, real_du
        ok(good and "own copy" in msg and tree_hash(R) == h and set(os.listdir(CC.kits_dir(Job()))) == kits0
           and not [e for e in os.listdir(R) if e.startswith(CC.TMP)] and len(_store(R)["all_draft_store"]) == len(before["all_draft_store"]) + 1,
           f"Mac: not enough disk for real copies -> refused in plain words, nothing left in CapCut's folder, no kit ({msg[:70]}...)")
        # a drive that cannot clone / hard-link: a real copy, the same bytes
        a, b = os.path.join(base, "mac_fast", "a.bin"), os.path.join(base, "mac_fast", "b.bin")
        open(a, "wb").write(os.urandom(4096))
        real_os_link = CC.os.link
        CC.os.link = lambda *x, **k: (_ for _ in ()).throw(OSError("no links on this drive"))
        try:
            CC._clone(a, b)
        finally:
            CC.os.link = real_os_link
        ok(open(b, "rb").read() == open(a, "rb").read() and not os.path.samefile(a, b), "a drive that cannot clone or hard-link gets a real copy")
    finally:
        pin.__exit__()
        if saved is None:
            os.environ.pop(CC.ENV_SYSTEM, None)
        else:
            os.environ[CC.ENV_SYSTEM] = saved


def docs_check():
    print("== What's new, CLAUDE.md, the page")
    wn = json.load(open(os.path.join(ROOT, "library", "whatsnew.json"), encoding="utf-8"))
    ids = [e["id"] for e in wn]
    fix = min([i for i, e in enumerate(wn) if str(e.get("title", "")).startswith(("Fix:", "Fixes:"))] or [len(wn)])
    e = wn[ids.index("2026-10-26-capcut-export")] if "2026-10-26-capcut-export" in ids else {}   # newer features may sit above it
    ok(e and e["date"] == "2026-10-26" and not e["title"].startswith("Fix") and e["items"] and e["try"]
       and ids.index(e["id"]) < fix and len(set(ids)) == len(ids) and not any(x in json.dumps(e) for x in (".py", "draft_content", "root_meta", "JSON", "kit.json")),
       "What's new: the CapCut entry among the features on top, plain words, no duplicate id")
    from tools._docs import docs_section, docs_text  # CLAUDE.md + the .claude/skills (this section: the editor-export skill)
    cl = docs_text()
    sec = docs_section("## CapCut project")
    ok(0 <= cl.find("## Premiere Pro project") < cl.find("## CapCut project") and all(x in sec for x in (
        "python -m studio.capcut", "Open in CapCut", "9.6", "encrypt", "pictures", "has not been opened in CapCut yet", "out/capcut", "Close CapCut"))
       and "Final Cut Pro and CapCut cannot read it" not in cl, "the docs: the CapCut section next to Premiere's, with its honest limits")
    ok(all(x in sec for x in ("draft_info.json", "Cmd+Q", "Not tested on a real Mac yet", "Containers/com.lemon.lvoverseas", "--check")),
       "the docs: CapCut for Mac (draft_info.json, quitting CapCut, its folders, not tested on a real Mac yet + what to ask a Mac member for)")
    ok("Fast export to CapCut" in sec and "--capcut" in sec and "Premiere-only for now" not in sec,
       "the docs: the CapCut section points at Fast export to CapCut (skip the render)")
    i = ids.index("2026-10-26-capcut-mac-fix") if "2026-10-26-capcut-mac-fix" in ids else -1
    mf = wn[i] if i >= 0 else {}
    feats = [j for j, x in enumerate(wn[:max(i, 0)]) if not str(x.get("title", "")).startswith(("Fix:", "Fixes:"))]
    ok(mf and mf["title"].startswith("Fix:") and "Mac" in mf["title"] and mf["items"] and mf["try"] and feats and i > ids.index("2026-10-26-capcut-export")
       and all(str(x["title"]).startswith("Fix:") for x in wn[max(feats) + 1:i])
       and not any(x in json.dumps(mf) for x in (".py", "draft_", "JSON", "root_meta", "pgrep", "globalSetting", "container")),
       "What's new: a plain-words 'Fix: Open in CapCut ... Mac' entry among the fixes below the features")
    pg = open(os.path.join(ROOT, "app", "static", "index.html"), encoding="utf-8").read()
    en_ = json.load(open(os.path.join(ROOT, "app", "static", "i18n", "en.json"), encoding="utf-8"))   # the page's texts (interface languages)
    ok(pg.count("${ccBtn(") == 2 and "function ccGo(" in pg and "/api/capcut" in pg and "ccPaintAll()" in pg
       and 'th("idx.cc.button")' in pg and en_["idx.cc.button"] == "Open in CapCut",
       "the page: an Open in CapCut button next to each Download for Premiere Pro")
    sv = open(os.path.join(ROOT, "app", "server.py"), encoding="utf-8").read()
    ok("from app.capcut_api import bp" in sv, "the server registers the CapCut routes")
    rd = open(os.path.join(ROOT, "studio", "premiere.py"), encoding="utf-8").read()
    ok("CapCut: My videos -> Open in CapCut" in rd and "Final Cut Pro and CapCut cannot read" not in rd, "Premiere's READ_ME points CapCut users at Open in CapCut")
    ok("based on the CapCut workflow Papa Tahibou TALL shared (make_capcut.py)" in (CC.__doc__ or "").replace("Based", "based"), "the module credits Papa Tahibou TALL's workflow")


# ------------------------------------------------------------------ main
def main():
    targets = sys.argv[1:] or DEFAULT
    base = tempfile.mkdtemp(prefix="capcut_selftest_")
    print(f"synthetic CapCut folders in {base}")
    made_kits = []
    real_running = CC.capcut_running
    CC.capcut_running = lambda: False               # nothing here runs CapCut; the real check is tested on its own (name_checks)
    first = None
    pinned = os.environ.get(CC.ENV_INSIDE)
    os.environ[CC.ENV_INSIDE] = "0"                 # the checks below read the kit layout - also on a real Mac; the Mac checks lift it
    try:
        name_checks()
        mac_unit_checks()
        root = make_drafts(os.path.join(base, "main"))
        tpl_folder = os.path.join(root, "0717")
        tpl_hash = tree_hash(tpl_folder)
        results = []
        for t in targets:
            try:
                job = PR.Job(t)
            except PR.ExportError as e:
                print(f"== {t}: skipped ({e})"); continue
            print(f"== {t}")
            before = _store(root)
            kits0 = set(os.listdir(CC.kits_dir(job))) if os.path.isdir(CC.kits_dir(job)) else set()
            t0 = time.time()
            man = CC.export(t, drafts=root, again=True, quiet=True)
            made_kits.append(man["kit"])
            ok(not man.get("existing") and man["state"] == "done", f"{t}: made in {time.time() - t0:.1f} s: CapCut -> Projects -> \"{man['name']}\"")
            d, by_id = check_project(man, t, t, root, before, tpl_hash, tpl_folder)
            cross_check(d, by_id, man, t, t, base)
            cam = camera_check(d, by_id, man, t)
            results.append((t, man["engine"], man["seconds"], [x["clips"] for x in man["tracks"]["video"]], len(man["tracks"]["audio"]),
                            man["keyframes"], cam))
            if first is None:
                first = t
                m2 = CC.export(t, drafts=root, quiet=True)
                ok(m2.get("existing") and m2["draft_folder"] == man["draft_folder"] and len(_store(root)["all_draft_store"]) == len(before["all_draft_store"]) + 1,
                   f"{t}: the same video again = the project already in CapCut (no copy)")
                m3 = CC.export(t, drafts=root, again=True, quiet=True)
                made_kits.append(m3["kit"])
                ok(m3["name"] == man["name"] + " 2" and os.path.isdir(m3["draft_folder"]) and m3["kit"] != man["kit"],
                   f"{t}: --again makes \"{m3['name']}\" with its own kit")
                kits1 = {k for k in os.listdir(CC.kits_dir(job)) if os.path.isdir(os.path.join(CC.kits_dir(job), k))} - kits0
                ok(len(kits1) == 2, f"{t}: one kit per CapCut project ({sorted(kits1)})")
                ours = CC.Template(man["draft_folder"])
                ok(ours.ours and [os.path.basename(r[0]) for r in CC.list_templates(root)][0] == "0717",
                   "a project this studio made can be a template, but the member's own comes first")
                # a studio step rewrites a file the kit hard-links (a re-cut, a re-render): the earlier CapCut project is not "the same"
                links = lambda r: os.stat(os.path.join(man["kit"], *r.split("/"))).st_nlink
                shared = [r for r in sorted(man["media_stat"]) if r != man["final"] and not r.startswith("audio/sfx/") and links(r) >= 3]
                rel = next((r for r in shared if r.startswith("media/")), shared[0] if shared else None)    # the project's file + both kits
                if not rel:
                    print(f"  (no project file shared by both kits of {t}: the rewritten-file check is skipped)")
                if rel:
                    kp = os.path.join(man["kit"], *rel.split("/"))
                    st0 = os.stat(kp)
                    os.utime(kp, ns=(st0.st_atime_ns, st0.st_mtime_ns + 5 * 10**9))     # through the shared link: the project's file too
                    try:
                        old = {m["kit"]: m for m in CC.kits_of(job)}
                        m4 = CC.export(t, drafts=root, quiet=True)
                        made_kits.append(m4["kit"])
                    finally:
                        os.utime(kp, ns=(st0.st_atime_ns, st0.st_mtime_ns))
                    after = {m["kit"]: m for m in CC.kits_of(job)}
                    ok(old[man["kit"]]["changed"] == [rel] and not old[man["kit"]]["fresh"] and not m4.get("existing")
                       and any('Your earlier CapCut project "' in x and "made again" in x for x in m4["plain"])
                       and after[man["kit"]]["changed"] == [] and after[m4["kit"]]["changed"] == [rel],
                       f"{t}: a kit file rewritten since ({rel}): not 'already in CapCut' - a new project \"{m4['name']}\", whose note says the "
                       "earlier one may show the new clips")
        if not sys.argv[1:]:
            synthetic_check(base, root, tpl_hash, tpl_folder)
            if first:
                real_template_check(base, first, base)
        if first and not sys.argv[1:]:
            refusal_checks(base, first)
            mac_checks(base, first)
            mac_container_check(base, first)
            api_check(base, first)
        loud_check(base)
        free_space_check(base)
        fast_checks(base)
        fast_mac_checks(base)
        docs_check()
        print("\n== summary")
        for t, eng, sec, v, na, kf, cam in results:
            print(f"  {t[:40]:40s} {eng:12s} {sec:5.1f} s  V1/V2 {v}  audio tracks {na:2d}  keyframes {kf:4d}  camera {cam}")
    finally:
        CC.capcut_running = real_running
        if pinned is None:
            os.environ.pop(CC.ENV_INSIDE, None)
        else:
            os.environ[CC.ENV_INSIDE] = pinned
        if os.environ.get("CC_KEEP") != "1":
            for k in made_kits:
                shutil.rmtree(k, ignore_errors=True)
            for t in targets:
                try:
                    kd = CC.kits_dir(PR.Job(t))
                    for e in os.listdir(kd):
                        p = os.path.join(kd, e)
                        km = PR._j(os.path.join(p, "kit.json")) or {}
                        if str(km.get("drafts_root", "")).startswith(base):
                            shutil.rmtree(p, ignore_errors=True)
                    if os.path.isdir(kd) and not [e for e in os.listdir(kd) if not e.endswith(".lock")]:
                        shutil.rmtree(kd, ignore_errors=True)
                except (PR.ExportError, OSError):
                    pass
            shutil.rmtree(base, ignore_errors=True)
        else:
            print(f"kept: {base}")
    if FAILED:
        raise SystemExit(f"{len(FAILED)} FAILED: " + "; ".join(FAILED[:10]))
    print(f"\nALL OK ({N[0]} checks)")


if __name__ == "__main__":
    main()
