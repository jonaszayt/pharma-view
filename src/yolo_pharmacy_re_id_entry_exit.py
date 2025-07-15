import os
import cv2
import json
import time
import numpy as np
import torch
from ultralytics import YOLO
import csv
import onnxruntime

########################################################
# HELPER FUNCTIONS
########################################################
def get_bbox_center(box):
    """Return the center (x, y) of a bounding box."""
    xmin, ymin, xmax, ymax = box
    return int((xmin + xmax) / 2), int((ymin + ymax) / 2)

def random_color():
    """Generate a random BGR color tuple."""
    return (np.random.randint(0, 256), np.random.randint(0, 256), np.random.randint(0, 256))

########################################################
# RE-IDENTIFICATION CLASS (Optimized Version)
########################################################
class ReIDHandler:
    """
    Manages re-identification with two key optimizations:
    1. Uses CUDAExecutionProvider for GPU acceleration.
    2. Batches all new detections in a frame for a single inference call.
    """
    def __init__(self, model_path, similarity_threshold=0.85, gallery_timeout=120):
        # Use GPU if available
        self.session = onnxruntime.InferenceSession(model_path, providers=['CUDAExecutionProvider', 'CPUExecutionProvider'])
        self.input_name = self.session.get_inputs()[0].name
        self.output_name = self.session.get_outputs()[0].name
        
        self.similarity_threshold = similarity_threshold
        self.gallery_timeout = gallery_timeout
        
        # State tracking
        self.gallery = {}
        self.active_tracks = {}
        self.next_master_id = 1
        print(f"[INFO] Re-ID Handler initialized on {self.session.get_providers()}.")

    def _preprocess_batch(self, person_crops):
        """Preprocesses a batch of person crops for the Re-ID model."""
        batch_tensors = []
        for crop in person_crops:
            resized = cv2.resize(crop, (128, 256))
            rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
            tensor = np.array(rgb, dtype=np.float32) / 255.0
            tensor = np.transpose(tensor, (2, 0, 1)) # HWC to CHW
            batch_tensors.append(tensor)
        return np.array(batch_tensors)

    def _get_embeddings_batch(self, person_crops):
        """Extracts feature embeddings from a batch of person crops."""
        if not person_crops:
            return []
        
        preprocessed_batch = self._preprocess_batch(person_crops)
        
        # Pad the batch if it's smaller than the model's required size
        required_batch_size = 16
        num_actual_images = preprocessed_batch.shape[0]
        if num_actual_images < required_batch_size:
            padding = np.zeros((required_batch_size - num_actual_images, 3, 256, 128), dtype=np.float32)
            padded_batch = np.concatenate((preprocessed_batch, padding), axis=0)
        else:
            padded_batch = preprocessed_batch

        all_embeddings = self.session.run([self.output_name], {self.input_name: padded_batch})[0]
        
        # Get embeddings only for our actual images
        embeddings = all_embeddings[:num_actual_images]

        # Normalize embeddings
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        # Avoid division by zero
        norms[norms == 0] = 1e-6
        return embeddings / norms

    def _cosine_similarity(self, emb1, emb2):
        return np.dot(emb1, emb2.T)

    def update(self, frame, track_ids, boxes):
        """Processes tracks using optimized batch inference."""
        current_tracker_ids = set(track_ids)
        
        # 1. Handle lost tracks
        lost_tracker_ids = set(self.active_tracks.keys()) - current_tracker_ids
        for tracker_id in lost_tracker_ids:
            track_info = self.active_tracks.pop(tracker_id)
            master_id = track_info['master_id']
            last_embedding = track_info['last_embedding']
            self.gallery[master_id] = [last_embedding, time.time()]

        # 2. Clean up old gallery tracks
        current_time = time.time()
        expired_ids = [mid for mid, (_, ts) in self.gallery.items() if current_time - ts > self.gallery_timeout]
        for mid in expired_ids:
            del self.gallery[mid]
            
        # 3. Identify NEW tracks and process them in a batch
        new_tracker_ids = [tid for tid in track_ids if tid not in self.active_tracks]
        
        if new_tracker_ids:
            new_person_crops = []
            new_id_to_box_map = {}
            for tid, box in zip(track_ids, boxes):
                if tid in new_tracker_ids:
                    person_crop = frame[box[1]:box[3], box[0]:box[2]]
                    if person_crop.size > 0:
                        new_person_crops.append(person_crop)
                        new_id_to_box_map[tid] = box

            new_embeddings = self._get_embeddings_batch(new_person_crops)
            
            for i, tid in enumerate(list(new_id_to_box_map.keys())):
                current_embedding = new_embeddings[i:i+1]
                
                best_match_id, max_similarity = -1, 0.0
                for master_id, (gallery_emb, _) in self.gallery.items():
                    similarity = self._cosine_similarity(current_embedding, gallery_emb).item()
                    if similarity > self.similarity_threshold and similarity > max_similarity:
                        max_similarity = similarity
                        best_match_id = master_id
                
                if best_match_id != -1:
                    master_id_to_assign = best_match_id
                    del self.gallery[master_id_to_assign]
                else:
                    master_id_to_assign = self.next_master_id
                    self.next_master_id += 1
                
                self.active_tracks[tid] = {'master_id': master_id_to_assign, 'last_embedding': current_embedding}

        # 4. Create the final map of tracker_id to master_id for the current frame
        return {tid: self.active_tracks[tid]['master_id'] for tid in track_ids if tid in self.active_tracks}

########################################################
# CORE LOGIC CLASSES
########################################################
class ZoneManager:
    def __init__(self, json_path):
        self.zones = self._load_zones_from_json(json_path)
        self.zone_colors = {z["id"]: random_color() for z in self.zones}
        print(f"[INFO] Loaded {len(self.zones)} zones.")

    def _load_zones_from_json(self, json_path):
        with open(json_path, 'r') as f:
            data = json.load(f)
        return data["zones"]

    def check_point_in_zones(self, cx, cy):
        for zone in self.zones:
            polygon = zone["points"]
            if cv2.pointPolygonTest(np.array(polygon, dtype=np.int32), (cx, cy), False) > 0:
                return zone["id"]
        return None

    def draw_zones(self, frame):
        for zone in self.zones:
            zid = zone["id"]
            pts = np.array(zone["points"], dtype=np.int32).reshape(-1, 1, 2)
            cv2.polylines(frame, [pts], isClosed=True, color=self.zone_colors[zid], thickness=2)
            x0, y0 = zone["points"][0]
            cv2.putText(frame, zid, (x0, y0 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

class DwellTracker:
    """
    Tracks and logs entry/exit events for each person in each zone.
    """
    def __init__(self):
        self.current_person_zone = {}
        self.event_log = []

    def update(self, oid, current_zone_id):
        """Checks for zone changes and logs entry/exit events."""
        previous_zone_id = self.current_person_zone.get(oid)

        if current_zone_id != previous_zone_id:
            timestamp = time.time()
            
            if previous_zone_id is not None:
                self.event_log.append({
                    'master_id': oid, 'zone_id': previous_zone_id,
                    'event_type': 'exit', 'timestamp': timestamp
                })

            if current_zone_id is not None:
                self.event_log.append({
                    'master_id': oid, 'zone_id': current_zone_id,
                    'event_type': 'entry', 'timestamp': timestamp
                })
            
            self.current_person_zone[oid] = current_zone_id

    def save_event_log_to_csv(self, output_path="dwell_events.csv"):
        """Saves the event log to a CSV file."""
        final_timestamp = time.time()
        for oid, zone_id in self.current_person_zone.items():
            if zone_id is not None:
                self.event_log.append({
                    'master_id': oid, 'zone_id': zone_id,
                    'event_type': 'exit', 'timestamp': final_timestamp
                })

        print(f"[INFO] Saving dwell events to {output_path}...")
        if not self.event_log:
            print("[INFO] No events to save.")
            return
            
        with open(output_path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['master_id', 'zone_id', 'event_type', 'timestamp'])
            writer.writeheader()
            for event in self.event_log:
                event['timestamp'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(event['timestamp']))
                writer.writerow(event)
        print("[INFO] Save complete.")

########################################################
# MAIN APPLICATION
########################################################
def run_analysis(stream_url, zones_file, reid_model_path="osnet_x0_25_msmt17.onnx"):
    """Main function to run the dwell time analysis application."""
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    print(f"[INFO] Using device: {device}")

    # Initialize components
    model = YOLO("yolov8n.pt")
    zone_manager = ZoneManager(zones_file)
    dwell_tracker = DwellTracker()
    reid_handler = ReIDHandler(reid_model_path)

    # Configure and open stream
    os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"
    cap = cv2.VideoCapture(stream_url, cv2.CAP_FFMPEG)
    if not cap.isOpened():
        print(f"[ERROR] Cannot open stream: {stream_url}")
        return
    print("[INFO] Stream opened successfully. Press 'q' to exit.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("[WARN] Frame grab failed.")
                break

            # Run YOLOv8 tracking
            results = model.track(source=frame, persist=True, conf=0.5, classes=[0], verbose=False)
            zone_manager.draw_zones(frame)

            if results and results[0].boxes.id is not None:
                boxes = results[0].boxes.xyxy.cpu().numpy().astype(int)
                tracker_ids = results[0].boxes.id.cpu().numpy().astype(int)

                master_id_map = reid_handler.update(frame, tracker_ids, boxes)

                for box, tracker_id in zip(boxes, tracker_ids):
                    if tracker_id not in master_id_map:
                        continue
                        
                    master_id = master_id_map[tracker_id]
                    cx, cy = get_bbox_center(box)
                    current_zone_id = zone_manager.check_point_in_zones(cx, cy)
                    
                    dwell_tracker.update(master_id, current_zone_id)

                    # --- Drawing annotations ---
                    xmin, ymin, _, _ = box
                    cv2.rectangle(frame, (box[0], box[1]), (box[2], box[3]), (0, 255, 0), 2)
                    cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)
                    
                    display_text = f"ID:{master_id}"
                    cv2.putText(frame, display_text, (xmin, ymin - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            cv2.imshow("YOLO Dwell Time Analysis", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("[INFO] Stream closed.")
        dwell_tracker.save_event_log_to_csv()

if __name__ == "__main__":
    stream_url = (
        "rtsp://eduardo:Farmacia@123"
        "@crzloja0102.ddns-intelbras.com.br:554/"
        "cam/realmonitor?channel=3&subtype=0"
    )
    # OR use a local file for testing:
    # stream_url = "path/to/your/video.mp4"
    zones_file = "zones.json"
    run_analysis(stream_url, zones_file)
