import os
import tempfile
import cv2
import yt_dlp
import base64
from typing import List, Tuple


class VideoService:
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
    
    async def extract_frames_from_url(self, video_url: str, max_frames: int = 5) -> List[Tuple[str, int]]:
        """
        Extract frames from video URL (YouTube/Vimeo)
        Returns list of (base64_image, frame_number) tuples
        """
        try:
            # Download video
            video_path = os.path.join(self.temp_dir, f'video_{hash(video_url)}.mp4')
            
            ydl_opts = {
                'format': 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720]',
                'merge_output_format': 'mp4',
                'outtmpl': video_path,
                'quiet': True,
                'no_warnings': True
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([video_url])
            
            if not os.path.exists(video_path):
                raise Exception("Video download failed")
            
            # Extract frames
            frames = []
            cap = cv2.VideoCapture(video_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            step = max(1, total_frames // max_frames)
            
            for i in range(0, total_frames, step):
                if len(frames) >= max_frames:
                    break
                
                cap.set(cv2.CAP_PROP_POS_FRAMES, i)
                ret, frame = cap.read()
                
                if ret:
                    # Convert frame to base64
                    _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                    frame_base64 = base64.b64encode(buffer).decode('utf-8')
                    frames.append((frame_base64, i))
            
            cap.release()
            
            # Cleanup
            try:
                os.remove(video_path)
            except:
                pass
            
            return frames
            
        except Exception as e:
            print(f"Video extraction error: {e}")
            raise Exception(f"Failed to extract frames: {str(e)}")
