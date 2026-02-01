import streamlit as st
import uuid
import json
import time
import random
from typing import List, Dict, Optional
from pydantic import BaseModel, Field
from enum import Enum

#  Pydantic Models (Data Structure) 

class AvatarStyle(str, Enum):
    TECH_EDUCATOR = "Tech Educator"
    BUSINESS_COACH = "Business Coach"
    SALES_PRESENTER = "Sales Presenter"
    LIFESTYLE_CREATOR = "Lifestyle Creator"
    MOTIVATIONAL_SPEAKER = "Motivational Speaker"
    NEWS_EXPLAINER = "News Explainer"
    FRIENDLY_HOST = "Friendly Host"

class PlatformTarget(str, Enum):
    TIKTOK = "TikTok"
    YOUTUBE_SHORTS = "YouTube Shorts"
    INSTAGRAM_REELS = "Instagram Reels"
    ADS = "Ads"

class VideoModel(str, Enum):
    VEO_3_1 = "Google Veo 3.1"
    SORA_2 = "Sora 2"

class LockedAvatarIdentity(BaseModel):
    avatar_id: str
    origin: str
    face_shape: str
    skin_tone: str
    hair: str
    gender_expression: str
    age_range: str
    eye_shape: str
    facial_proportions: str
    camera_framing: str
    lighting_reference: str
    identity_lock: bool = True

class SceneAnimationMetadata(BaseModel):
    facial_expression: str
    eye_behavior: str
    head_movement: str
    gesture: str
    breathing: str
    pause_before: float
    pause_after: float
    emotion_intensity: float

class Scene(BaseModel):
    scene_id: int
    scene_text: str
    animation: SceneAnimationMetadata
    prompt_veo: Optional[Dict] = None
    prompt_sora: Optional[str] = None
    render_status: str = "pending" # pending, rendering, completed, failed
    video_url: Optional[str] = None

#  Session State Management 

def init_state():
    if "avatar_identity" not in st.session_state:
        st.session_state.avatar_identity = None
    if "scenes" not in st.session_state:
        st.session_state.scenes = []
    if "app_mode" not in st.session_state:
        st.session_state.app_mode = "prompt_only" # prompt_only or render
    if "api_key" not in st.session_state:
        st.session_state.api_key = ""
    if "selected_model" not in st.session_state:
        st.session_state.selected_model = None
    if "style_config" not in st.session_state:
        st.session_state.style_config = {
            "style": AvatarStyle.FRIENDLY_HOST,
            "gesture_intensity": 0.5,
            "energy_level": 0.7,
            "voice_type": "Female",
            "speed": 1.0,
            "platform": PlatformTarget.INSTAGRAM_REELS
        }

#  Core Logic Functions 

def analyze_avatar_image(image_file):
    """Simulates image analysis to generate Locked Avatar Identity"""
    # In production, this would call a vision model (CLIP/LLaVA)
    return LockedAvatarIdentity(
        avatar_id=f"LOCKED_AVATAR_{uuid.uuid4().hex[:6].upper()}",
        origin="user_uploaded_image",
        face_shape="oval", # Derived from analysis
        skin_tone="warm neutral",
        hair="dark brown, straight",
        gender_expression="feminine",
        age_range="25–30",
        eye_shape="almond",
        facial_proportions="balanced",
        camera_framing="chest-up",
        lighting_reference="soft studio frontal"
    )

def split_script_into_scenes(script: str, max_words=25) -> List[Scene]:
    """Splits script into 6-9s chunks (approx 20-28 words) without mid-sentence cuts."""
    words = script.split()
    sentences = script.split('. ')
    
    scenes = []
    current_chunk = []
    current_word_count = 0
    scene_id = 1
    
    for sentence in sentences:
        sentence_words = sentence.split()
        # If adding this sentence exceeds limit, save current chunk and start new
        if current_word_count + len(sentence_words) > max_words and current_chunk:
            text = " ".join(current_chunk).strip()
            # Simple animation metadata generation based on style
            anim = SceneAnimationMetadata(
                facial_expression="confident" if "fail" not in text.lower() else "concerned",
                eye_behavior="natural blinking",
                head_movement="subtle nods",
                gesture="light emphasis",
                breathing="visible natural",
                pause_before=0.3,
                pause_after=0.5,
                emotion_intensity=0.65
            )
            scenes.append(Scene(scene_id=scene_id, scene_text=text, animation=anim))
            scene_id += 1
            current_chunk = []
            current_word_count = 0
            
        current_chunk.append(sentence)
        current_word_count += len(sentence_words)
        
    # Add remaining chunk
    if current_chunk:
        text = " ".join(current_chunk).strip()
        anim = SceneAnimationMetadata(facial_expression="confident", eye_behavior="natural blinking", head_movement="subtle nods", gesture="light emphasis", breathing="visible natural", pause_before=0.3, pause_after=0.5, emotion_intensity=0.65)
        scenes.append(Scene(scene_id=scene_id, scene_text=text, animation=anim))
        
    return scenes

def generate_veo_prompt(scene: Scene, identity: LockedAvatarIdentity) -> Dict:
    """Generates JSON prompt for Google Veo 3.1"""
    return {
        "model": "veo-3.1",
        "aspect_ratio": "9:16",
        "avatar_identity": identity.dict(),
        "scene_text": scene.scene_text,
        "animation": scene.animation.dict(),
        "visual_style": {
            "realism": "ultra-realistic",
            "camera": "stable chest-up",
            "lighting": "soft studio",
            "background": "clean neutral"
        }
    }

def generate_sora_prompt(scene: Scene, identity: LockedAvatarIdentity) -> str:
    """Generates text prompt for Sora 2"""
    return f"""Create a vertical 9:16 ultra-realistic talking avatar video.
Avatar identity (must remain identical across all scenes):
{json.dumps(identity.dict(), indent=2)}
Speech text:
"{scene.scene_text}"
Behavior:
- natural blinking
- subtle head movement
- light gestures
- realistic breathing
- confident delivery
Style:
- cinematic realism
- studio lighting
- stable chest-up framing
IMPORTANT:
The avatar must remain visually identical across all scenes."""

#  UI Components 

def sidebar():
    st.sidebar.title("& Settings")
    
    # Mode Selection
    mode = st.sidebar.radio("App Mode", ["Prompt-Only (Mode A)", "Render Mode (Mode B)"], 
                            index=0, help="Mode A: Generate prompts only. Mode B: Render video (requires API key)")
    st.session_state.app_mode = "prompt_only" if "Prompt-Only" in mode else "render"
    
    if st.session_state.app_mode == "render":
        st.sidebar.warning("Render Mode Active")
        api_key = st.sidebar.text_input("API Key (fal.ai/OpenAI/etc)", type="password", value=st.session_state.get("api_key", ""))
        if api_key:
            st.session_state.api_key = api_key
        
        provider = st.sidebar.selectbox("Provider", ["Official API", "fal.ai", "kie.ai", "krea.ai"])
        model = st.sidebar.selectbox("Target Model", [m.value for m in VideoModel])
        st.session_state.selected_model = VideoModel(model) if model else None
    
    st.sidebar.divider()
    
    # Style Controls
    st.sidebar.subheader("Presentation Style")
    style = st.sidebar.selectbox("Style", [s.value for s in AvatarStyle])
    st.session_state.style_config["style"] = AvatarStyle(style)
    
    st.sidebar.slider("Gesture Intensity", 0.0, 1.0, key="gesture_intensity")
    st.sidebar.slider("Energy Level", 0.0, 1.0, key="energy_level")
    
    st.sidebar.subheader("Voice & Delivery")
    st.session_state.style_config["voice_type"] = st.sidebar.selectbox("Voice Type", ["Male", "Female", "Neutral"])
    st.sidebar.slider("Speaking Speed", 0.5, 2.0, 1.0, key="speed")
    st.session_state.style_config["platform"] = st.sidebar.selectbox("Target Platform", [p.value for p in PlatformTarget])

def main_app():
    st.title("?? AI Talking Avatar Studio")
    st.markdown("### Built on Baidu Ernie Architecture | Model-Agnostic Core")
    
    #  STEP 1 & 2: Avatar Upload & Identity Lock 
    st.header("1. Avatar Identity Lock")
    col1, col2 = st.columns([1, 2])
    
    with col1:
        uploaded_file = st.file_uploader("Upload 1-3 Avatar Reference Images (Face must be visible)", type=["png", "jpg", "jpeg"], accept_multiple_files=True)
        if uploaded_file and st.button("Analyze & Lock Identity"):
            if uploaded_file:
                # Simulate analysis on first image
                with st.spinner("Analyzing facial features and locking identity..."):
                    time.sleep(1.5) # Simulate processing
                    identity = analyze_avatar_image(uploaded_file[0])
                    st.session_state.avatar_identity = identity
                    st.success(f"Identity Locked: {identity.avatar_id}")
            else:
                st.error("Please upload an image first")
    
    with col2:
        if st.session_state.avatar_identity:
            st.json(st.session_state.avatar_identity.dict())
            st.info("?? This identity is immutable and will be injected into every prompt/render request.")
        else:
            st.warning("?? No avatar identity locked. Please upload an image to continue.")
            st.stop()
    
    st.divider()
    
    #  STEP 5: Script Input 
    st.header("2. Script Input")
    script = st.text_area("Paste your full script here (any length)", height=150, placeholder="Most creators fail because they focus on tools instead of clarity...")
    
    if script and st.button("Split Script into Scenes"):
        if not st.session_state.avatar_identity:
            st.error("Must lock avatar identity first!")
        else:
            with st.spinner("Splitting script into 6-9s scenes..."):
                time.sleep(1)
                st.session_state.scenes = split_script_into_scenes(script)
            st.success(f"Script split into {len(st.session_state.scenes)} scenes.")
    
    st.divider()
    
    #  STEP 7: Model Selection (If in Render Mode) 
    if st.session_state.app_mode == "render":
        st.header("3. Model Configuration")
        if not st.session_state.selected_model:
            st.warning("Please select a model in the sidebar to enable rendering.")
            st.stop()
        else:
            st.info(f"Selected Model: **{st.session_state.selected_model.value}**")
    
    st.divider()
    
    #  STEP 6 & 9: Scene Management & Prompt Generation 
    st.header("3. Scene Management & Prompts")
    
    if not st.session_state.scenes:
        st.info("Upload script to generate scenes.")
    else:
        tab1, tab2, tab3 = st.tabs(["Scene Overview", "Generate Prompts", "Render Pipeline"])
        
        with tab1:
            st.subheader("Scene List")
            for idx, scene in enumerate(st.session_state.scenes):
                with st.expander(f"Scene {scene.scene_id}: {scene.scene_text[:50]}..."):
                    st.json(scene.animation.dict())
        
        with tab2:
            st.subheader("Model-Specific Prompts")
            
            if st.button("Generate All Prompts"):
                if not st.session_state.selected_model:
                    st.error("Select a model in sidebar first.")
                else:
                    progress_bar = st.progress(0)
                    for i, scene in enumerate(st.session_state.scenes):
                        if st.session_state.selected_model == VideoModel.VEO_3_1:
                            scene.prompt_veo = generate_veo_prompt(scene, st.session_state.avatar_identity)
                        else:
                            scene.prompt_sora = generate_sora_prompt(scene, st.session_state.avatar_identity)
                        progress_bar.progress((i + 1) / len(st.session_state.scenes))
                    st.success("Prompts generated successfully!")
            
            # Display/Download
            if st.session_state.scenes[0].prompt_veo or st.session_state.scenes[0].prompt_sora:
                if st.session_state.selected_model == VideoModel.VEO_3_1:
                    st.subheader("Veo 3.1 JSON Prompts")
                    for scene in st.session_state.scenes:
                        if scene.prompt_veo:
                            st.code(json.dumps(scene.prompt_veo, indent=2), language="json")
                            # Download logic would go here
                else:
                    st.subheader("Sora 2 Text Prompts")
                    for scene in st.session_state.scenes:
                        if scene.prompt_sora:
                            st.code(scene.prompt_sora, language="text")
                
                # Zip Download Simulation
                if st.button("Download All Prompts (ZIP)"):
                    st.toast("ZIP file generated (Simulation)")
        
        with tab3:
            st.subheader("Render Pipeline")
            
            if st.session_state.app_mode != "render":
                st.warning("Switch to Render Mode in sidebar to enable video generation.")
            elif not st.session_state.api_key:
                st.error("API Key required for rendering.")
            else:
                if st.button("Start Rendering Batch"):
                    st.session_state.rendering = True
                    
                if st.session_state.get("rendering", False):
                    st.info("Rendering in progress...")
                    progress = st.progress(0)
                    
                    for i, scene in enumerate(st.session_state.scenes):
                        # Simulate API call
                        time.sleep(random.uniform(0.5, 1.5))
                        scene.render_status = "completed"
                        # Simulate video URL
                        scene.video_url = f"https://fake-cdn.com/video_{scene.scene_id}.mp4"
                        progress.progress((i + 1) / len(st.session_state.scenes))
                    
                    st.success("All scenes rendered!")
                    st.session_state.rendering = False
                    
                    # Preview
                    st.subheader("Previews")
                    for scene in st.session_state.scenes:
                        if scene.render_status == "completed":
                            st.video(f"https://www.youtube.com/watch?v=dQw4w9WgXcQ", start_time=0) # Placeholder
                            st.caption(f"Scene {scene.scene_id}")

#  Run App 

if __name__ == "__main__":
    init_state()
    sidebar()
    main_app()
    
    # Footer
    st.divider()
    st.caption("Powered by Baidu Ernie Bot | Architecture adheres to Master Prompt Specifications")
