from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("save-email/", views.save_email, name="save_email"),
    path("noise-check/", views.noise_check, name="noise_check"),
    path("practice/", views.practice, name="practice"),
    path(
        "get-sheet-music/<int:song_id>/", views.get_sheet_music, name="get_sheet_music"
    ),
    path("classify-audio/", views.classify_audio, name="classify_audio"),
    path(
        "text-audio-input-label/",
        views.text_audio_input_label,
        name="text_audio_input_label",
    ),
    path("check-noise-level/", views.check_noise_level, name="check_noise_level"),
    path("song-selection/", views.song_selection, name="song_selection"),
    path("predict-song/", views.predict_song, name="predict_song"),
    path("feedback-and-beyond/", views.feedback_and_beyond, name="feedback_and_beyond"),
    path("save-audio1/", views.save_audio1, name="save_audio1"),
    path("save-audio2/", views.save_audio2, name="save_audio2"),
    path(
        "save-recording-audio/", views.save_recording_audio, name="save_recording_audio"
    ),
    path("analyze-posture/", views.analyze_posture_api, name="analyze_posture_api"),
    path("save-posture-image/", views.save_posture_image, name="save_posture_image"),
    # path(
    #     "vibrotactile-feedback-setup-chk/",
    #     views.vibrotactile_feedback_setup_chk,
    #     name="vibrotactile_feedback_setup_chk",
    # ),
    path("save-global-good/", views.save_global_good, name="save_global_good"),
    path("reset-posture-image/", views.reset_posture_image, name="reset_posture_image"),
    path("get-default-ip/", views.get_default_ip, name="get_default_ip"),
]
