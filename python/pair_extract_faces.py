"""Face extraction for one real/fake video pair.

From each video, NUM_FRAMES frames are sampled. In every sampled frame the
faces are detected with the dlib frontal face detector (HOG) and only the
largest face is kept. Its box is enlarged by PADDING pixels on every side
(clipped to the frame), cropped and resized to FACE_SIZE with bicubic
interpolation.

Crops are written to <out_dir>/real_crops and <out_dir>/fake_crops as
cropped_frame_<i>.png, where <i> is the position of the frame among the
sampled frames (0-based). A frame without a detected face gives no crop.

Usage:
    python pair_extract_faces.py <real_video> <fake_video> <out_dir> [n_frames=20] [padding=30]
"""

import glob
import os
import sys

import cv2
import dlib

NUM_FRAMES = 20          # frames sampled from each video
PADDING = 30             # pixels added on every side of the face box
FACE_SIZE = (300, 300)   # size of the saved face crop (width, height)

_DETECTOR = None


def get_detector():
    """dlib frontal face detector, created once per process."""
    global _DETECTOR
    if _DETECTOR is None:
        _DETECTOR = dlib.get_frontal_face_detector()
    return _DETECTOR


def frame_indices(total_frames, n_frames=NUM_FRAMES):
    """Indices of the frames sampled from a video with total_frames frames.

    Sampling starts at frame round(total_frames / 40) and moves forward by
    total_frames // n_frames frames (by 1 frame if the video is too short).
    """
    start = round(total_frames / 40)
    step = total_frames // n_frames if total_frames > start + n_frames else 1
    indices, current = [], start
    while len(indices) < n_frames and current < total_frames:
        indices.append(current)
        current += step
    return indices


def largest_face(frame_bgr, detector=None):
    """Box (left, top, right, bottom) of the largest face in the frame, or None."""
    if detector is None:
        detector = get_detector()
    faces = detector(cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY), 0)
    if len(faces) == 0:
        return None
    best = max(faces, key=lambda f: (f.right() - f.left()) * (f.bottom() - f.top()))
    return best.left(), best.top(), best.right(), best.bottom()


def imwrite(path, image):
    """cv2.imwrite that also works with non-ASCII characters in the path."""
    ok, buf = cv2.imencode(os.path.splitext(path)[1] or '.png', image)
    if not ok:
        raise IOError('Could not encode image: %s' % path)
    buf.tofile(path)


def extract_and_process_video_frames(video_path, output_folder,
                                     num_frames_to_extract=NUM_FRAMES,
                                     padding=PADDING):
    """Writes the face crops of one video and returns how many were written.

    Crops left in output_folder by an earlier run are removed first, so the
    folder holds only the crops of this video.
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise IOError('Cannot open video: %s' % video_path)

    os.makedirs(output_folder, exist_ok=True)
    for old_crop in glob.glob(os.path.join(glob.escape(output_folder), 'cropped_frame_*.png')):
        os.remove(old_crop)

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    detector = get_detector()
    name = os.path.basename(video_path)
    written = 0

    for i, frame_no in enumerate(frame_indices(total_frames, num_frames_to_extract)):
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_no)
        ret, frame = cap.read()
        if not ret or frame is None:
            break

        box = largest_face(frame, detector)
        if box is None:
            print('[WARN] %s: no face in sampled frame %d (frame %d), skipped.'
                  % (name, i, frame_no))
            continue

        left, top, right, bottom = box
        height, width = frame.shape[:2]
        x1, y1 = max(0, left - padding), max(0, top - padding)
        x2, y2 = min(width, right + padding), min(height, bottom + padding)
        crop = frame[y1:y2, x1:x2]
        if crop.size == 0:
            print('[WARN] %s: empty face crop in sampled frame %d, skipped.' % (name, i))
            continue

        crop = cv2.resize(crop, FACE_SIZE, interpolation=cv2.INTER_CUBIC)
        imwrite(os.path.join(output_folder, 'cropped_frame_%d.png' % i), crop)
        written += 1

    cap.release()
    return written


def extract_pair(real_video, fake_video, out_dir, n_frames=NUM_FRAMES, padding=PADDING):
    """Face crops of a real/fake pair; returns (real_crop_dir, fake_crop_dir)."""
    real_dir = os.path.join(out_dir, 'real_crops')
    fake_dir = os.path.join(out_dir, 'fake_crops')
    n_real = extract_and_process_video_frames(real_video, real_dir, n_frames, padding)
    n_fake = extract_and_process_video_frames(fake_video, fake_dir, n_frames, padding)
    print('[INFO] face crops: real=%d fake=%d' % (n_real, n_fake))
    return real_dir, fake_dir


def main():
    if len(sys.argv) < 4:
        print('usage: python pair_extract_faces.py <real_video> <fake_video> <out_dir> '
              '[n_frames=20] [padding=30]', file=sys.stderr)
        sys.exit(2)
    n_frames = int(sys.argv[4]) if len(sys.argv) > 4 else NUM_FRAMES
    padding = int(sys.argv[5]) if len(sys.argv) > 5 else PADDING
    extract_pair(sys.argv[1], sys.argv[2], sys.argv[3], n_frames, padding)


if __name__ == '__main__':
    main()
