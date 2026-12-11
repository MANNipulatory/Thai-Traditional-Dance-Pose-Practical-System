# -*- coding: utf-8 -*-
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, current_app
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import cv2
import mediapipe as mp
import numpy as np
import json
from flask_migrate import Migrate
from datetime import datetime
from pytz import timezone

uralt = ''
minmax = 25
#firstpic
lmainshoulder = 86
rmainshoulder = 137
lmainelbow = 70
rmainelbow = 77
lmainwrist = 36
rmainwrist = 6
#secondpic
slmainshoulder = 121
srmainshoulder = 67
slmainelbow = 74
srmainelbow = 28
slmainwrist = 37
srmainwrist = 52
#thirdpic
tlmainshoulder = 115
trmainshoulder = 65
tlmainelbow = 57
trmainelbow = 26
tlmainwrist = 11
trmainwrist = 47

flmainshoulder = 53
frmainshoulder = 125
flmainelbow = 39
frmainelbow = 78
flmainwrist = 53
frmainwrist = 40

ilmainshoulder = 87
irmainshoulder = 139
ilmainelbow = 56
irmainelbow = 66
ilmainwrist = 39
irmainwrist = 10

listgroup = [[lmainshoulder,rmainshoulder,lmainelbow,rmainelbow,lmainwrist,rmainwrist],[slmainshoulder,srmainshoulder,slmainelbow,srmainelbow,slmainwrist,srmainwrist],[tlmainshoulder,trmainshoulder,tlmainelbow,trmainelbow,tlmainwrist,trmainwrist],[flmainshoulder,frmainshoulder,flmainelbow,frmainelbow,flmainwrist,frmainwrist],[ilmainshoulder,irmainshoulder,ilmainelbow,irmainelbow,ilmainwrist,irmainwrist]]

videos = [
    {
        'video_path':  'ผาลา2.mp4',
        'name': 'ท่าผาลา (ควรเริ่มปฎิบัติจากด้านขวาก่อนเพื่อให้โปรเเกรมตรวจจับได้อย่างแม่นยำที่สุด)',
        'details': 'ประกอบไปด้วยนาฏยศัพท์วงบนและนางนอน เอียงข้างมือนางนอนมือซ้ายตั้งวงบน มือขวานางนอน ยกมือขวาขึ้นแล้วจีบข้างเข้าหาตัว(จีบปรกข้าง)',
        'sdetails' : ' แล้วม้วนมือออกเป็นวงบนมือซ้ายลดระดับมาที่ระดับเอวข้างลำตัว แล้วพลิกปลายนิ้วชี้ลงพื้นเป็นท่านางนอน (สามารถเริ่มปฏิบัติได้ทั้งมือซ้ายและมือขวา)'
    },
    {
        'video_path': 'kaek2.mp4',
        'name': 'ท่าแขกเต้า (ควรเริ่มปฎิบัติจากด้านขวาก่อนเพื่อให้โปรเเกรมตรวจจับได้อย่างแม่นยำที่สุด)',
        'details': 'เริ่มจากมือขวาจีบปกข้างและมือซ้ายจีบหงายใต้ศอก จากนั้นเคลื่อนทั้งสองมือมาด้านซ้ายมือพอถึงด้านซ้ายแล้วค่อยคลายจีบออกแล้วม้วนมือเปลี่ยนเป็นตั้งวงทั้ง 2 มือ (มือขวาจะตั้งวงประมาณระดับเอวอยู๋ด้านล่างมือซ้าย มือซ้ายอยู๋บนมือขวาในท่าตั้งวง)จากนั้นมือซ้ายจีบปกข้างและมือขวาจีบหงายใต้ศอก(สามารถเริ่มปฏิบัติได้ทั้งมือซ้ายและมือขวา)',
        'sdetails' : ' '
    },
    {
        'video_path': 'pamorn2.mp4',
        'name': 'ท่าภมรเคล้า (ควรเริ่มปฎิบัติจากด้านขวาก่อนเพื่อให้โปรเเกรมตรวจจับได้อย่างแม่นยำที่สุด)',
        'details': 'เริ่มจาก มือขวาตั้งวงบน มือซ้ายจีบตะแขงเข้าหาตัวชิดกับข้อมือขวา หัวเอียงด้านขวาจากนั้นเคลื่อนมือไปพร้อมกัน สลับจากขวาไปซ้าย มือซ้ายตั้งวงบน มือขวาจีบตะแคงเข้าหาตัวชิดกับข้อมือซ้าย หัวเอียงด้านซ้าย(สามารถเริ่มปฏิบัติได้ทั้งด้านซ้ายและมือขวา)',
        'sdetails' : ''
    },
    {
        'video_path': 'sod2.mp4',
        'name': 'ท่าสอดสร้อย (ควรเริ่มปฎิบัติจากด้านขวาก่อนเพื่อให้โปรเเกรมตรวจจับได้อย่างแม่นยำที่สุด)',
        'details': 'มือขวาจีบไว้ที่เอว มือซ้ายตั้งวงบน จากนั้นมือซ้ายลดวงลงจีบคว่ำและหงายมือขวาขึ้นเป็นนางนอนพลิกมือซ้ายเป็นจีบล่างและพลิกมือขวาอีกทีเป็นตั้งวงบน ',
        'sdetails' : ' (สามารถเริ่มปฏิบัติได้ทั้งมือซ้ายและมือขวา)'
    },
    {
        'video_path': 'cherd2.mp4',
        'name': 'ท่าเฉิดฉิน (ควรเริ่มปฎิบัติจากด้านขวาก่อนเพื่อให้โปรเเกรมตรวจจับได้อย่างแม่นยำที่สุด)',
        'details': 'เริ่มจาก มือขวาตั้งวงและมือซ้ายจีบด้านหน้าลำตัวให้อยู่ระดับปากจากนั้นมือขวาหมุนข้อมือออกจากตัวเป็นแบบตั้งวงผายมือขึ้น มือซ้ายคลายจีบแล้วตั้งวงข้างหน้าระดับปาก เอียงหัวไปด้านมือขวา (ให้ทำพร้อมกันทั้งซ้ายและขวา) ต่อมามือซ้ายเคลื่อนมือไปเป็นตั้งวงบนอีกฝั่ง และมือขวาจีบเข้าหาตัวแทนที่มือซ้ายอยู่ตรงระดับปาก (ให้ทำพร้อมกันทั้งซ้ายและขวา)จากนั้นม้วนมือขวาออกแล้วตั้งวงข้างหน้าระดับปาก มือซ้ายหมุนข้อมือออกจากตัวเป็นตั้งวงผายมือขึ้น(ตั้งวงเทิด) (ให้ทำพร้อมกันทั้งซ้ายและขวา) ',
        'sdetails' : '(สามารถเริ่มปฏิบัติได้ทั้งมือซ้ายและมือขวา)'
    }
]
exercise_images = [
    {'id': 1, 'path': '1.jpg','name' : 'ผาลา','image1':'ผาลา1.jpg','image2':'ผาลา2.png','image3':'ผาลา3.jpg','image4':'ผาลา4.jpg','image5':'ผาลา5.jpg'},
    {'id': 2, 'path': 'keak1.PNG' , 'name' : 'เเขกเต้า','image1':'keak1.PNG','image2':'kaek2.PNG','image3':'kaek3.PNG','image4':'kaek4.PNG','image5':'kaek5.PNG'},
    {'id': 3, 'path': 'pamorn1.PNG' , 'name' : 'ภมรเคล้า','image1':'pamorn1.PNG','image2':'pamorn2.PNG','image3':'pamorn3.PNG','image4':'pamorn4.PNG','image5':'pamorn5.PNG'},
    {'id': 4, 'path': 'sod1.PNG' , 'name' : 'สอดสร้อย','image1':'sod1.PNG','image2':'sod2.PNG','image3':'sod3.PNG','image4':'sod4.PNG','image5':'sod5.PNG'},
    {'id': 5, 'path': 'cherd1.PNG' , 'name' : 'เฉิดฉิน','image1':'cherd1.PNG','image2':'cherd2.PNG','image3':'cherd3.PNG','image4':'cherd4.PNG','image5':'cherd5.PNG'}
    # Add more images as needed
]

# Initialize Flask application
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SECRET_KEY'] = 'your_secret_key_here'  # Needed for flash messages and secure cookies
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ALLOWED_EXTENSIONS'] = {'mp4'}
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Define User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# Define Result model
class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    image_id = db.Column(db.Integer, nullable=False)
    image_name = db.Column(db.String(300), nullable=False)
    video_path = db.Column(db.String(300), nullable=False)
    result_data = db.Column(db.String(300), nullable=False)
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())
    c1l = db.Column(db.String(300), nullable=False)
    c1r = db.Column(db.String(300), nullable=False)
    c2l = db.Column(db.String(300), nullable=False)
    c2r = db.Column(db.String(300), nullable=False)
    c3l = db.Column(db.String(300), nullable=False)
    c3r = db.Column(db.String(300), nullable=False)
    c4l = db.Column(db.String(300), nullable=False)
    c4r = db.Column(db.String(300), nullable=False)
    c5l = db.Column(db.String(300), nullable=False)
    c5r = db.Column(db.String(300), nullable=False)
    c6l = db.Column(db.String(300), nullable=False)
    c6r = db.Column(db.String(300), nullable=False)
    c7l = db.Column(db.String(300), nullable=False)
    c7r = db.Column(db.String(300), nullable=False)
    c8l = db.Column(db.String(300), nullable=False)
    c8r = db.Column(db.String(300), nullable=False)


# Routes
@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            session['user_id'] = user.id  # Store user id in session
            flash('Login successful!', 'success')
            return redirect(url_for('home'))  # Redirect to home page after login
        else:
            flash('Login unsuccessful. Please check username and password.', 'danger')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/home')
def home():
    user_id = session.get('user_id')
    if user_id:
        user = User.query.get(user_id)
        return render_template('home.html', user=user)  # Pass user object to template
    else:
        flash('Please log in to access this page.', 'warning')
        return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username already exists. Please choose a different one.', 'danger')
            return redirect(url_for('register'))

        new_user = User(username=username)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/exercise')
def exercise():
    user_id = session.get('user_id')
    if user_id:
        user = User.query.get(user_id)
        return render_template('exercise.html', user=user, exercise_images=exercise_images, selected_image_id=1)
    else:
        flash('Please log in to access this page.', 'warning')
        return redirect(url_for('login'))

@app.route('/video_content')
def video_content():
    user_id = session.get('user_id')
    if user_id:
        user = User.query.get(user_id)
        return render_template('video_content.html', user=user,videos=videos)
    else:
        flash('Please log in to access this page.', 'warning')
        return redirect(url_for('login'))
    # Assuming you want to pass some data to video_content.html, modify as needed


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/video_upload/<int:image_id>', methods=['GET', 'POST'])
def video_upload(image_id):
    user_id = session.get('user_id')
    if not user_id:
        flash('Please log in to upload videos.', 'warning')
        return redirect(url_for('login'))
    
    user = User.query.get(user_id)

    # Fetch the image name from exercise_images
    image_name = None
    for image in exercise_images:
        if image['id'] == image_id:
            image_name = image['name']
            break

    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part', 'danger')
            return redirect(request.url)
        
        file = request.files['file']
        if file.filename == '':
            flash('No selected file', 'danger')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            result_data = process_video(image_id, file_path)
            
            # Store the name along with other data in the Result table
            new_result = Result(user_id=user_id, image_id=image_id,video_path=file_path, result_data=result_data[0],image_name = image_name,c1l = result_data[1],c1r = result_data[2],c2l = result_data[3],c2r = result_data[4],c3l = result_data[5],c3r = result_data[6],c4l = result_data[7],c4r = result_data[8],c5l = result_data[9],c5r = result_data[10],c6l = result_data[11],c6r = result_data[12],c7l = result_data[13],c7r = result_data[14],c8l = result_data[15],c8r = result_data[16])
            db.session.add(new_result)
            db.session.commit()

            # Redirect to the result page after processing
            return redirect(url_for('result', result=result_data, user=user))

        else:
            flash('Invalid file type. Only MP4 files are allowed.', 'danger')
            return redirect(request.url)

    return render_template('upload.html', image_id=image_id, user=user)


@app.route('/result/<int:result_id>')
def result_detail(result_id):
    user_id = session.get('user_id')
    if user_id:
        user = User.query.get(user_id)
        result = Result.query.get_or_404(result_id)
        
        # Assuming 'result.image_id' contains the image ID
        image_id = result.image_id
        
        # Find the corresponding image from exercise_images
        selected_image = next((image for image in exercise_images if image['id'] == image_id), None)
        
        return render_template('result_detail.html', result=result, user=user, selected_image=selected_image)
    else:
        flash('Please log in to access this page.', 'warning')
        return redirect(url_for('login'))

    


@app.route('/result')
def result():
    user_id = session.get('user_id')
    if user_id:
        user = User.query.get(user_id)
        latest_result = Result.query.filter_by(user_id=user_id).order_by(Result.timestamp.desc()).first()
        
        if latest_result:
            selected_image = next((image for image in exercise_images if image['id'] == latest_result.image_id), None)
        else:
            selected_image = None

        return render_template('result.html', user=user, latest_result=latest_result, selected_image=selected_image)
    else:
        flash('Please log in to access this page.', 'warning')
        return redirect(url_for('login'))

@app.route('/practical_record')
def practical_record():
    user_id = session.get('user_id')
    if not user_id:
        flash('Please log in to access this page.', 'warning')
        return redirect(url_for('login'))
    
    user = User.query.get(user_id)
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('login'))

    results = Result.query.filter_by(user_id=user_id).order_by(Result.timestamp.desc()).all()  # Order by timestamp descending
    for result in results:
        utc_time = result.timestamp.replace(tzinfo=timezone('UTC'))
        bangkok_time = utc_time.astimezone(timezone('Asia/Bangkok'))
        result.timestamp_bangkok = bangkok_time.strftime('%Y-%m-%d %H:%M:%S')
    return render_template('practical_record.html', user=user, results=results)
@app.route('/disclaimer')
def disclaimer():
    user_id = session.get('user_id')
    if user_id:
        user = User.query.get(user_id)
        return render_template('disclaimer.html', user=user,videos=videos)
    else:
        flash('Please log in to access this page.', 'warning')
        return redirect(url_for('login'))
@app.route('/loading', methods=['GET'])
def loading():

    return redirect(url_for('result', result=result_data,user=user))
    
@app.route('/save_selected_image', methods=['POST'])
def save_selected_image():
    data = request.json
    selected_image_id = data.get('imageId')
    
    # Example: Save selected_image_id to a database or perform other actions
    print(f"Received selected image ID: {selected_image_id}")
    
    # Return a response (optional)
    return jsonify({'message': 'Image ID received and processed'})
def process_video(image_id, file_path):
    def calculate_angle(A, B, C):
        A = np.array(A)
        B = np.array(B)
        C = np.array(C)

        # Create vectors AB and BC
        AB = B - A
        BC = C - B

        # Calculate the dot product of AB and BC
        dot_product = np.dot(AB, BC)

        # Calculate the magnitudes of AB and BC
        magnitude_AB = np.linalg.norm(AB)
        magnitude_BC = np.linalg.norm(BC)

        # Calculate the cosine of the angle
        cos_theta = dot_product / (magnitude_AB * magnitude_BC)

        # Handle possible floating point precision issues
        cos_theta = np.clip(cos_theta, -1.0, 1.0)

        # Calculate the angle in radians
        angle_radians = np.arccos(cos_theta)

        # Calculate the cross product of AB and BC
        cross_product = np.cross(AB, BC)

        # Convert the angle to degrees
        angle_degrees = np.degrees(angle_radians)

        # Determine the sign of the angle using the cross product's z-component
        if cross_product[2] < 0:
            angle_degrees = 360 - angle_degrees

        return angle_degrees

    def readnode(video):
        mp_pose = mp.solutions.pose
        pose = mp_pose.Pose()
        cap = cv2.VideoCapture(video)

        RealTimenode = []

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            # Convert the image to RGB
            image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Process the image with MediaPipe
            results = pose.process(image_rgb)

            # Extract keypoints only if pose landmarks are detected
            if results.pose_landmarks:
                landmarks = results.pose_landmarks.landmark

                # Draw the detected keypoints on the frame
                mp.solutions.drawing_utils.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

                # Extract the necessary keypoints
                lshoulder = [landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].x,
                             landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].y,
                             landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER.value].z]
                lelbow = [landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].x,
                          landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].y,
                          landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW.value].z]
                lwrist = [landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].x,
                          landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].y,
                          landmarks[mp_pose.PoseLandmark.RIGHT_WRIST.value].z]
                rshoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                             landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y,
                             landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].z]
                relbow = [landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
                          landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y,
                          landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].z]
                rwrist = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x,
                          landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y,
                          landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].z]
                lthumb = [landmarks[mp_pose.PoseLandmark.RIGHT_THUMB.value].x,
                          landmarks[mp_pose.PoseLandmark.RIGHT_THUMB.value].y,
                          landmarks[mp_pose.PoseLandmark.RIGHT_THUMB.value].z]
                rthumb = [landmarks[mp_pose.PoseLandmark.LEFT_THUMB.value].x,
                          landmarks[mp_pose.PoseLandmark.LEFT_THUMB.value].y,
                          landmarks[mp_pose.PoseLandmark.LEFT_THUMB.value].z]
                rhip = [landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].x,
                        landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].y,
                        landmarks[mp_pose.PoseLandmark.LEFT_HIP.value].z]
                lhip = [landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].x,
                        landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].y,
                        landmarks[mp_pose.PoseLandmark.RIGHT_HIP.value].z]

                lshoulderang = calculate_angle(lhip, lshoulder, lelbow)
                rshoulderang = calculate_angle(rhip, rshoulder, relbow)
                lelbowang = calculate_angle(lshoulder, lelbow, lwrist)
                relbowang = calculate_angle(rshoulder, relbow, rwrist)
                lwristang = calculate_angle(lelbow, lwrist, lthumb)
                rwristang = calculate_angle(relbow, rwrist, rthumb)

                RealTimenode.append([lshoulderang, rshoulderang, lelbowang, relbowang, lwristang, rwristang])

            # Display the frame

            # Break the loop if 'q' is pressed
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        # Release the video capture object and close all windows
        cap.release()
        cv2.destroyAllWindows()
        return RealTimenode

    def euclidean_distance(p1, p2):
        """
        Calculate the Euclidean distance between two points.

        Args:
        p1, p2: Points represented as lists or arrays of coordinates.

        Returns:
        The Euclidean distance between the two points.
        """
        return abs(p1 - p2)

    def dtw_distance_1d(s1, s2):
        """
        Calculate the Dynamic Time Warping distance between two 1D sequences.

        Args:
        s1, s2: 1D sequences to compare (lists or arrays).

        Returns:
        The DTW distance between the two sequences.
        """

        # Length of sequences
        n, m = len(s1), len(s2)

        # Create a distance matrix and initialize with infinity
        dtw_matrix = np.zeros((n + 1, m + 1)) + np.inf

        # Initialize the starting point with 0
        dtw_matrix[0, 0] = 0

        # Calculate the distances
        for i in range(1, n + 1):
            for j in range(1, m + 1):
                cost = euclidean_distance(s1[i - 1], s2[j - 1])
                # Calculate accumulated cost plus choose the minimum path
                dtw_matrix[i, j] = cost + min(dtw_matrix[i - 1, j], dtw_matrix[i, j - 1], dtw_matrix[i - 1, j - 1])

        # Return the DTW distance
        return dtw_matrix[n, m]

    def alt(clip):
        movecheck = []
        keyframe = []
        indicator = []
        found1 = [False]
        found2 = [False]
        found3 = [False]
        found4 = [False]
        found5 = [False]
        for i in clip:
            if i[0] > lmainshoulder - minmax and i[0] < lmainshoulder + minmax and i[1] > rmainshoulder - minmax and i[
                1] < rmainshoulder + minmax and i[2] > lmainelbow - minmax and i[2] < lmainelbow + minmax and i[
                3] > rmainelbow - minmax and i[3] < rmainelbow + minmax and i[4] > lmainwrist - minmax and i[
                4] < lmainwrist + minmax and i[5] > rmainwrist - minmax and i[5] < rmainwrist + minmax:
                if not found1[0]:
                    indicator.append("1")
                    found1.append(i)
                    found1[0] = True
            if i[0] > slmainshoulder - minmax and i[0] < slmainshoulder + minmax and i[
                1] > srmainshoulder - minmax and i[1] < srmainshoulder + minmax and i[2] > slmainelbow - minmax and i[
                2] < slmainelbow + minmax and i[3] > srmainelbow - minmax and i[3] < srmainelbow + minmax and i[
                4] > slmainwrist - minmax and i[4] < slmainwrist + minmax and i[5] > srmainwrist - minmax and i[
                5] < srmainwrist + minmax:
                if not found2[0]:
                    indicator.append("2")
                    found2.append(i)
                    found2[0] = True
            if i[0] > tlmainshoulder - minmax and i[0] < tlmainshoulder + minmax and i[
                1] > trmainshoulder - minmax and i[1] < trmainshoulder + minmax and i[2] > tlmainelbow - minmax and i[
                2] < tlmainelbow + minmax and i[3] > trmainelbow - minmax and i[3] < trmainelbow + minmax and i[
                4] > tlmainwrist - minmax and i[4] < tlmainwrist + minmax and i[5] > trmainwrist - minmax and i[
                5] < trmainwrist + minmax:
                if not found3[0]:
                    indicator.append("3")
                    found3.append(i)
                    found3[0] = True
            if i[0] > flmainshoulder - minmax and i[0] < flmainshoulder + minmax and i[
                1] > frmainshoulder - minmax and i[1] < frmainshoulder + minmax and i[2] > flmainelbow - minmax and i[
                2] < flmainelbow + minmax and i[3] > frmainelbow - minmax and i[3] < frmainelbow + minmax and i[
                4] > flmainwrist - minmax and i[4] < flmainwrist + minmax and i[5] > frmainwrist - minmax and i[
                5] < frmainwrist + minmax:
                if not found4[0]:
                    indicator.append("4")
                    found4.append(i)
                    found4[0] = True
            if i[0] > ilmainshoulder - minmax and i[0] < ilmainshoulder + minmax and i[
                1] > irmainshoulder - minmax and i[1] < irmainshoulder + minmax and i[2] > ilmainelbow - minmax and i[
                2] < ilmainelbow + minmax and i[3] > irmainelbow - minmax and i[3] < irmainelbow + minmax and i[
                4] > ilmainwrist - minmax and i[4] < ilmainwrist + minmax and i[5] > irmainwrist - minmax and i[
                5] < irmainwrist + minmax:
                if not found5[0]:
                    indicator.append("5")
                    found5.append(i)
                    found5[0] = True
        step = ''
        if '1' not in indicator:
                indicator.append('1')
        if '2' not in indicator:
                indicator.append('2')
        if '3' not in indicator:
                indicator.append('3')
        if '4' not in indicator:
                indicator.append('4')
        if '5' not in indicator:
                indicator.append('5')
        if indicator == ['1', '2', '3', '4', '5']:
            step = True
        else:
            step = False
        if found1[0] == True:
            keyframe.append(found1[1])
            movecheck.append(True)
        else:
            keyframe.append([0, 0, 0, 0, 0, 0])
            movecheck.append(False)
        if found2[0] == True:
            keyframe.append(found2[1])
            movecheck.append(True)
        else:
            keyframe.append([0, 0, 0, 0, 0, 0])
            movecheck.append(False)
        if found3[0] == True:
            keyframe.append(found3[1])
            movecheck.append(True)
        else:
            keyframe.append([0, 0, 0, 0, 0, 0])
            movecheck.append(False)
        if found4[0] == True:
            keyframe.append(found4[1])
            movecheck.append(True)
        else:
            keyframe.append([0, 0, 0, 0, 0, 0])
            movecheck.append(False)
        if found5[0] == True:
            keyframe.append(found5[1])
            movecheck.append(True)
        else:
            keyframe.append([0, 0, 0, 0, 0, 0])
            movecheck.append(False)
        lo = True
        for i in range(len(listgroup)):
            if movecheck[i] == False:
                lo = False
                listgroup[i] = [0, 0, 0, 0, 0, 0]
        if len(keyframe) == 5:
            fmovedistance = dtw_distance_1d(listgroup[0], keyframe[0])
            smovedistance = dtw_distance_1d(listgroup[1], keyframe[1])
            tmovedistance = dtw_distance_1d(listgroup[2], keyframe[2])
            fomovedistance = dtw_distance_1d(listgroup[3], keyframe[3])
            imovedistance = dtw_distance_1d(listgroup[4], keyframe[4])
        else:
            print("Keyframe error!")
        

        return [lo, fmovedistance, smovedistance, tmovedistance, fomovedistance, imovedistance, keyframe, step]

    # Your video processing logic goes here
    if image_id == 1:
        uralt = ''
        minmax = 30
        minmax2 = 20

        #firstpic
        lmainshoulder =255
        rmainshoulder = 125
        lmainelbow = 72
        rmainelbow =282
        lmainwrist = 26
        rmainwrist = 350
        #secondpic
        slmainshoulder = 265
        srmainshoulder = 95
        slmainelbow = 65
        srmainelbow = 315
        slmainwrist = 27
        srmainwrist = 335
        #thirdpic
        tlmainshoulder = 265
        trmainshoulder = 75
        tlmainelbow = 55
        trmainelbow = 315
        tlmainwrist = 342
        trmainwrist = 320

        flmainshoulder = 275
        frmainshoulder = 115
        flmainelbow = 53
        frmainelbow = 288
        flmainwrist = 27
        frmainwrist = 327

        ilmainshoulder = 270
        irmainshoulder = 137
        ilmainelbow = 48
        irmainelbow = 273
        ilmainwrist = 30
        irmainwrist = 12

        listgroup = [[lmainshoulder, rmainshoulder, lmainelbow, rmainelbow, lmainwrist, rmainwrist],
                     [slmainshoulder, srmainshoulder, slmainelbow, srmainelbow, slmainwrist, srmainwrist],
                     [tlmainshoulder, trmainshoulder, tlmainelbow, trmainelbow, tlmainwrist, trmainwrist],
                     [flmainshoulder, frmainshoulder, flmainelbow, frmainelbow, flmainwrist, frmainwrist],
                     [ilmainshoulder, irmainshoulder, ilmainelbow, irmainelbow, ilmainwrist, irmainwrist]]
        dense = readnode(file_path)
        k = alt(dense)
        if k[0] == True:
            uralt = "คุณอยู่ในระดับ : สวยงาม"
        else:
            minmax = 60
            k = alt(dense)
            if k[0] == True:
                uralt = "คุณอยู่ในระดับ : ถูกต้อง"
            else:
                minmax = 301
                k = alt(dense)
                uralt = "คุณอยู่ในระดับ : ต้องปรับปรุง"
        correctness_move1r = []
        correctness_move1l = []

        correctness_move2r = []
        correctness_move2l = []

        correctness_move3r = []
        correctness_move3l = []

        correctness_move4r = []
        correctness_move4l = []

        correctness_move5r = []
        correctness_move5l = []

        correctness_move6r = [' ']
        correctness_move6l = [' ']

        correctness_move7r = [' ']
        correctness_move7l = [' ']

        correctness_move8r = [' ']
        correctness_move8l = [' ']
        #first move
        if k[6][0][0] > listgroup[0][0]+minmax2:
            correctness_move1r.append('งอเเขนขวาเข้ามาเพิ่ม')
        elif k[6][0][0] < listgroup[0][0]-minmax2:
            correctness_move1r.append('กางเเขนขวาเพิ่มมากขึ้น')

        if k[6][0][2] > listgroup[0][2]+minmax2:
            correctness_move1r.append('กางศอกขวาออกมากขึ้น')
        elif k[6][0][2] < listgroup[0][2]-minmax2:
            correctness_move1r.append('งอศอกขวาเข้ามาเพิ่ม')

        if k[6][0][1] > listgroup[0][1]+minmax2:
            correctness_move1l.append('กางเเขนซ้ายเพิ่มมากขึ้น')
        elif k[6][0][1] < listgroup[0][1]-minmax2:
            correctness_move1l.append('งอเเขนซ้ายเข้ามาเพิ่ม')

        if k[6][0][3] > listgroup[0][3] + minmax2:
                correctness_move1l.append('งอศอกซ้ายเข้าหาตัวมากขึ้น')
        elif k[6][0][3] < listgroup[0][3] - minmax2:
                correctness_move1l.append('กางศอกซ้ายออกมากขึ้น')


        if k[6][0][5] < listgroup[0][5]-minmax2:
            correctness_move1l.append('หักข้อมือซ้ายขึ้นเพิ่ม')

        if k[6][0][4] < listgroup[0][4]-minmax2:
            correctness_move1r.append('หักข้อมือขวาลงไปเพิ่ม')





        #second move
        if k[6][1][0] > listgroup[1][0]+minmax2:
            correctness_move2r.append('งอเเขนขวาเข้ามาเพิ่ม')
        elif k[6][1][0] < listgroup[1][0]-minmax2:
            correctness_move2r.append('กางเเขนขวาเพิ่มมากขึ้น')

        if k[6][1][2] > listgroup[1][2]+minmax2:
            correctness_move2r.append('กางศอกขวาออกมากขึ้น')
        elif k[6][1][2] < listgroup[1][2]-minmax2:
            correctness_move2r.append('งอศอกขวาเข้ามาเพิ่ม')
        if k[6][1][4] < listgroup[1][4]-minmax2:
            correctness_move2r.append('หักข้อมือขวาขึ้นไปเพิ่ม')
        if k[6][1][1] > listgroup[1][1] + minmax2:
                correctness_move2l.append('กางเเขนซ้ายเพิ่มมากขึ้น')
        elif k[6][1][1] < listgroup[1][1] - minmax2:
                correctness_move2l.append('งอเเขนซ้ายเข้ามาเพิ่ม')
        if k[6][1][3] > listgroup[1][3] + minmax2:
                correctness_move2l.append('งอศอกซ้ายเข้าหาตัวมากขึ้น')
        elif k[6][1][3] < listgroup[1][3] - minmax2:
                correctness_move2l.append('กางศอกซ้ายออกมากขึ้น')

        if k[6][1][5] > listgroup[1][5]-minmax2:
            correctness_move2l.append('หักข้อมือซ้ายเข้ามาเพิ่ม')
        elif k[6][1][5] > listgroup[1][5]-minmax2:
            correctness_move2l.append('หักข้อมือซ้ายออกเพิ่ม')



        #third move
        if k[6][2][0] > listgroup[2][0]+minmax2:
            correctness_move3r.append('งอเเขนขวาเข้ามาเพิ่ม')
        elif k[6][2][0] < listgroup[2][0]-minmax2:
            correctness_move3r.append('กางเเขนขวาเพิ่มมากขึ้น')
        if k[6][2][1] > listgroup[2][1] + minmax2:
                correctness_move3l.append('กางเเขนซ้ายเพิ่มมากขึ้น')
        elif k[6][2][1] < listgroup[2][1] - minmax2:
                correctness_move3l.append('งอเเขนซ้ายเข้ามาเพิ่ม')
        if k[6][2][3] > listgroup[2][3] + minmax2:
                correctness_move3l.append('งอศอกซ้ายเข้าหาตัวมากขึ้น')
        elif k[6][2][3] < listgroup[2][3] - minmax2:
                correctness_move3l.append('กางศอกซ้ายออกมากขึ้น')
        if k[6][2][2] > listgroup[2][2]+minmax2:
            correctness_move3r.append('งอศอกขวาเข้ามาเพิ่ม')
        elif k[6][2][2] < listgroup[2][2]-minmax2:
            correctness_move3r.append('กางศอกขวาออกมากขึ้น')
        if k[6][2][5] < listgroup[2][5]-minmax2:
            correctness_move3l.append('หักข้อมือซ้ายขึ้นเพิ่ม')

        if k[6][2][4] < listgroup[2][4]-minmax2:
            correctness_move3r.append('หักข้อมือขวาลงไปเพิ่ม')

        #fourth move
        if k[6][3][0] > listgroup[3][0]+minmax2:
            correctness_move4r.append('งอเเขนขวาเข้ามาเพิ่ม')
        elif k[6][3][0] < listgroup[3][0]-minmax2:
            correctness_move4r.append('กางเเขนขวาเพิ่มมากขึ้น')
        if k[6][3][1] > listgroup[3][1] + minmax2:
                correctness_move4l.append('กางเเขนซ้ายเพิ่มมากขึ้น')
        elif k[6][3][1] < listgroup[3][1] - minmax2:
                correctness_move4l.append('งอเเขนซ้ายเข้ามาเพิ่ม')
        if k[6][3][3] > listgroup[3][3] + minmax2:
                correctness_move4l.append('งอศอกซ้ายเข้าหาตัวมากขึ้น')
        elif k[6][3][3] < listgroup[3][3] - minmax2:
                correctness_move4l.append('กางศอกซ้ายออกมากขึ้น')
        if k[6][3][2] > listgroup[3][2]+minmax2:
            correctness_move4r.append('งอศอกขวาเข้ามาเพิ่ม')
        elif k[6][3][2] < listgroup[3][2]-minmax2:
            correctness_move4r.append('กางศอกขวาออกมากขึ้น')

        if k[6][3][4] < listgroup[3][4]-minmax2:
            correctness_move4r.append('หักข้อมือขวาลงไปเพิ่ม')

        if k[6][3][5] < listgroup[3][5]-minmax2:
            correctness_move4l.append('หักข้อมือซ้ายขึ้นเพิ่ม')
        elif k[6][3][5] > listgroup[3][5]-minmax2:
            correctness_move4l.append('หักข้อมือซ้ายเข้าหาตัวเพิ่ม')


        #fift move
        if k[6][4][0] > listgroup[4][0]+minmax2:
            correctness_move5r.append('งอเเขนขวาเข้ามาเพิ่ม')
        elif k[6][4][0] < listgroup[4][0]-minmax2:
            correctness_move5r.append('กางเเขนขวาเพิ่มมากขึ้น')

        if k[6][4][2] > listgroup[4][2]+minmax2:
            correctness_move5r.append('กางศอกขวาออกมากขึ้น')
        elif k[6][4][2] < listgroup[4][2]-minmax2:
            correctness_move5r.append('งอศอกขวาเข้ามาเพิ่ม')

        if k[6][4][1] > listgroup[4][1]+minmax2:
            correctness_move5l.append('กางเเขนซ้ายเพิ่มมากขึ้น')
        elif k[6][4][1] < listgroup[4][1]-minmax2:
            correctness_move5l.append('งอเเขนซ้ายเข้ามาเพิ่ม')

        if k[6][4][3] > listgroup[4][3] + minmax2:
                correctness_move5l.append('งอศอกซ้ายเข้าหาตัวมากขึ้น')
        elif k[6][4][3] < listgroup[4][3] - minmax2:
                correctness_move5l.append('กางศอกซ้ายออกมากขึ้น')


        if k[6][4][5] < listgroup[4][5]-minmax2:
            correctness_move5l.append('หักข้อมือซ้ายขึ้นเพิ่ม')

        if k[6][4][4] < listgroup[4][4]-minmax2:
            correctness_move5r.append('หักข้อมือขวาลงไปเพิ่ม')
        c1r = ' '.join(correctness_move1r)
        c1l = ' '.join(correctness_move1l)

        c2r = ' '.join(correctness_move2r)
        c2l = ' '.join(correctness_move2l)

        c3r = ' '.join(correctness_move3r)
        c3l = ' '.join(correctness_move3l)

        c4r = ' '.join(correctness_move4r)
        c4l = ' '.join(correctness_move4l)

        c5r = ' '.join(correctness_move5r)
        c5l = ' '.join(correctness_move5l)

        c6r = ' '.join(correctness_move6r)
        c6l = ' '.join(correctness_move6l)

        c7r = ' '.join(correctness_move7r)
        c7l = ' '.join(correctness_move7l)

        c8r = ' '.join(correctness_move8r)
        c8l = ' '.join(correctness_move8l)
        result = [uralt, c1l, c1r, c2l, c2r, c3l, c3r, c4l, c4r, c5l, c5r, c6l, c6r, c7l, c7r, c8l, c8r]
        return result
    elif image_id == 2:
        uralt = ''
        minmax = 20
        minmax2 = 20

        #firstpic
        lmainshoulder =265
        rmainshoulder = 250
        lmainelbow = 26
        rmainelbow = 45
        lmainwrist = 75
        rmainwrist = 50
        #secondpic
        slmainshoulder = 100
        srmainshoulder = 110
        slmainelbow = 310
        srmainelbow = 330
        slmainwrist = 295
        srmainwrist = 310
        #thirdpic
        tlmainshoulder = 95
        trmainshoulder = 110
        tlmainelbow = 315
        trmainelbow = 330
        tlmainwrist = 295
        trmainwrist = 310

        flmainshoulder = 255
        frmainshoulder = 260
        flmainelbow = 30
        frmainelbow = 45
        flmainwrist = 52
        frmainwrist = 42

        ilmainshoulder = 251
        irmainshoulder = 245
        ilmainelbow = 34
        irmainelbow = 45
        ilmainwrist = 75
        irmainwrist = 50
        listgroup = [[lmainshoulder,rmainshoulder,lmainelbow,rmainelbow,lmainwrist,rmainwrist],[slmainshoulder,srmainshoulder,slmainelbow,srmainelbow,slmainwrist,srmainwrist],[tlmainshoulder,trmainshoulder,tlmainelbow,trmainelbow,tlmainwrist,trmainwrist],[flmainshoulder,frmainshoulder,flmainelbow,frmainelbow,flmainwrist,frmainwrist],[ilmainshoulder,irmainshoulder,ilmainelbow,irmainelbow,ilmainwrist,irmainwrist]]
        dense = readnode(file_path)
        k = alt(dense)
        if k[0] == True:
            uralt = "คุณอยู่ในระดับ : สวยงาม"
        else:
            minmax = 50
            k = alt(dense)
            if k[0] == True:
                uralt = "คุณอยู่ในระดับ : ถูกต้อง"
            else:
                minmax = 300
                k = alt(dense)
                uralt = "คุณอยู่ในระดับ : ต้องปรับปรุง"

        correctness_move1r = [' ']
        correctness_move1l = [' ']

        correctness_move2r = [' ']
        correctness_move2l = [' ']

        correctness_move3r = [' ']
        correctness_move3l = [' ']

        correctness_move4r = [' ']
        correctness_move4l = [' ']

        correctness_move5r = [' ']
        correctness_move5l = [' ']

        correctness_move6r = [' ']
        correctness_move6l = [' ']

        correctness_move7r = [' ']
        correctness_move7l = [' ']

        correctness_move8r = [' ']
        correctness_move8l = [' ']
        # first move
        if k[6][0][0] > listgroup[0][0]+minmax2:
            correctness_move1r.append('จีบสูงเกินไป')
        elif k[6][0][0] < listgroup[0][0]-minmax2:
            correctness_move1r.append('จีบต่ำเกินไป')

        if k[6][0][2] > listgroup[0][2]+minmax2:
            correctness_move1r.append('กางศอกขวาออกมากขึ้น')
        elif k[6][0][2] < listgroup[0][2]-minmax2:
            correctness_move1r.append('งอศอกขวาเข้ามาเพิ่ม')

        if k[6][0][1] > listgroup[0][1]+minmax2:
            correctness_move1l.append('ดึงเเขนซ้ายกลับมาเพิ่ม')
        elif k[6][0][1] < listgroup[0][1]-minmax2:
            correctness_move1l.append('ดันเเขนซ้ายออกไปเพิ่ม')
        if k[6][0][3] > listgroup[0][3] + minmax2:
                correctness_move1l.append('หักศอกซ้ายลงมากขึ้น')
        elif k[6][0][3] < listgroup[0][3] - minmax2:
                correctness_move1l.append('หักศอกซ้ายขึ้นมากขึ้น')

        if k[6][0][5] < listgroup[0][5]-minmax2:
            correctness_move1l.append('หักข้อมือซ้ายขึ้นเพิ่ม')

        if k[6][0][4] < listgroup[0][4]-minmax2:
            correctness_move1r.append('หักข้อมือขวาลงไปเพิ่ม')





        #second move
        if k[6][1][0] > listgroup[1][0]+minmax2:
            correctness_move2r.append('ดันเเขนขวาออกไปเพิ่ม')
        elif k[6][1][0] < listgroup[1][0]-minmax2:
            correctness_move2r.append('ดึงเเขนขวากลับมาเพิ่ม')

        if k[6][1][2] > listgroup[1][2]+minmax2:
            correctness_move2r.append('หักศอกขวาขึ้นเพิ่่ม')
        elif k[6][1][2] < listgroup[1][2]-minmax2:
            correctness_move2r.append('งอศอกขวาลงมาเพิ่ม')
        if k[6][1][4] < listgroup[1][4]-minmax2:
            correctness_move2r.append('หักข้อมือขวาขึ้นไปเพิ่ม')
        if k[6][1][1] > listgroup[1][1] + minmax2:
                correctness_move2l.append('ดึงเเขนซ้ายกลับมาเพิ่ม')
        elif k[6][1][1] < listgroup[1][1] - minmax2:
                correctness_move2l.append('กางเเขนซ้ายเพิ่มขึ้น')
        if k[6][1][3] > listgroup[1][3] + minmax2:
                correctness_move2l.append('หักศอกซ้ายขึ้นเพิ่ม')
        elif k[6][1][3] < listgroup[1][3] - minmax2:
                correctness_move2l.append('หักศอกซ้ายลงเพิ่ม')


        if k[6][1][5] < listgroup[1][5]-minmax2:
            correctness_move2r.append('หักข้อมือซ้ายขึ้นเพิ่ม')
        if k[6][1][4] < listgroup[1][4]-minmax2:
            correctness_move1r.append('หักข้อมือขวาขึ้นเพิ่ม')


        #third move
        if k[6][2][0] > listgroup[2][0]+minmax2:
            correctness_move3r.append('ดันเเขนขวาออกไปเพิ่ม')
        elif k[6][2][0] < listgroup[2][0]-minmax2:
            correctness_move3r.append('ดึงเเขนขวากลับมาเพิ่ม')
        if k[6][2][1] > listgroup[2][1] + minmax2:
                correctness_move3l.append('ดึงเเขนซ้ายกลับมาเพิ่ม')
        elif k[6][2][1] < listgroup[2][1] - minmax2:
                correctness_move3l.append('กางเเขนซ้ายเพิ่มขึ้น')
        if k[6][2][3] > listgroup[2][3] + minmax2:
                correctness_move3l.append('หักศอกซ้ายขึ้นเพิ่ม')
        elif k[6][2][3] < listgroup[2][3] - minmax2:
                correctness_move3l.append('หักศอกซ้ายลงเพิ่ม')
        if k[6][2][2] > listgroup[2][2]+minmax2:
            correctness_move3r.append('หักศอกขวาขึ้นเพิ่่ม')
        elif k[6][2][2] < listgroup[2][2]-minmax2:
            correctness_move3r.append('งอศอกขวาลงมาเพิ่ม')
        if k[6][2][5] > listgroup[2][5]-minmax2:
            correctness_move3l.append('หักข้อมือซ้ายลงมาเพิ่ม')

        if k[6][2][4] > listgroup[2][4]-minmax2:
            correctness_move3r.append('หักข้อมือขวาขึ้นเพิ่ม')

        #fourth move
        if k[6][3][0] > listgroup[3][0]+minmax2:
            correctness_move4r.append('หุบเเขนขวาเข้ามาเพิ่ม')
        elif k[6][3][0] < listgroup[3][0]-minmax2:
            correctness_move4r.append('กางเเขนขวาเพิ่มมากขึ้น')
        if k[6][3][1] > listgroup[3][1] + minmax2:
                correctness_move4l.append('ดึงเเขนซ้ายกลับมามากขึ้น')
        elif k[6][3][1] < listgroup[3][1] - minmax2:
                correctness_move4l.append('ดันเเขนซ้ายออกเพิ่ม')
        if k[6][3][3] > listgroup[3][3] + minmax2:
                correctness_move4l.append('หักศอกซ้ายลงมากขึ้น')
        elif k[6][3][3] < listgroup[3][3] - minmax2:
                correctness_move4l.append('กางศอกซ้ายขึ้นมากขึ้น')
        if k[6][3][2] > listgroup[3][2]+minmax2:
            correctness_move4r.append('กางศอกขวาออกมากขึ้น')
        elif k[6][3][2] < listgroup[3][2]-minmax2:
            correctness_move4r.append('งอศอกขวาเข้ามาเพิ่ม')

        if k[6][3][4] > listgroup[3][4]-minmax2:
            correctness_move4r.append('หักข้อมือขวาขึ้นไปเพิ่ม')

        if k[6][3][5] > listgroup[3][5]-minmax2:
            correctness_move4l.append('หักข้อมือซ้ายขึ้นเพิ่ม')



        #fift move
        if k[6][4][0] > listgroup[4][0]+minmax2:
            correctness_move5r.append('จีบสูงเกินไป')
        elif k[6][4][0] < listgroup[4][0]-minmax2:
            correctness_move5r.append('จีบต่ำเกินไป')

        if k[6][4][2] > listgroup[4][2]+minmax2:
            correctness_move5r.append('กางศอกขวาออกมากขึ้น')
        elif k[6][4][2] < listgroup[4][2]-minmax2:
            correctness_move5r.append('งอศอกขวาเข้ามาเพิ่ม')

        if k[6][4][1] > listgroup[4][1]+minmax2:
            correctness_move5l.append('ดึงเเขนซ้ายกลับมาเพิ่ม')
        elif k[6][4][1] < listgroup[4][1]-minmax2:
            correctness_move5l.append('ดันเเขนซ้ายออกไปเพิ่ม')
        if k[6][4][3] > listgroup[4][3] + minmax2:
                correctness_move5l.append('หักศอกซ้ายลงมากขึ้น')
        elif k[6][4][3] < listgroup[4][3] - minmax2:
                correctness_move5l.append('หักศอกซ้ายขึ้นมากขึ้น')

        if k[6][4][5] < listgroup[4][5]-minmax2:
            correctness_move5l.append('หักข้อมือซ้ายขึ้นเพิ่ม')

        if k[6][4][4] < listgroup[4][4]-minmax2:
            correctness_move5r.append('หักข้อมือขวาลงไปเพิ่ม')
        c1r = ' '.join(correctness_move1r)
        c1l = ' '.join(correctness_move1l)

        c2r = ' '.join(correctness_move2r)
        c2l = ' '.join(correctness_move2l)

        c3r = ' '.join(correctness_move3r)
        c3l = ' '.join(correctness_move3l)

        c4r = ' '.join(correctness_move4r)
        c4l = ' '.join(correctness_move4l)

        c5r = ' '.join(correctness_move5r)
        c5l = ' '.join(correctness_move5l)

        c6r = ' '.join(correctness_move6r)
        c6l = ' '.join(correctness_move6l)

        c7r = ' '.join(correctness_move7r)
        c7l = ' '.join(correctness_move7l)

        c8r = ' '.join(correctness_move8r)
        c8l = ' '.join(correctness_move8l) #เเขกเต้า
        result = [uralt, c1l, c1r, c2l, c2r, c3l, c3r, c4l, c4r, c5l, c5r, c6l, c6r, c7l, c7r, c8l, c8r]
        return result
    elif image_id == 3:
        #ภมรเคล้า
        uralt = ''
        minmax = 25
        minmax2 = 20

        #firstpic
        lmainshoulder = 255
        rmainshoulder = 301
        lmainelbow = 50
        rmainelbow =20
        lmainwrist = 30
        rmainwrist = 50
        #secondpic
        slmainshoulder = 265
        srmainshoulder = 308
        slmainelbow = 50
        srmainelbow = 23
        slmainwrist = 22
        srmainwrist = 52
        #thirdpic
        tlmainshoulder = 280
        trmainshoulder = 80
        tlmainelbow = 330
        trmainelbow = 340
        tlmainwrist = 283
        trmainwrist = 285

        flmainshoulder = 264
        frmainshoulder = 308
        flmainelbow = 60
        frmainelbow = 30
        flmainwrist = 35
        frmainwrist = 55

        ilmainshoulder = 255
        irmainshoulder = 298
        ilmainelbow = 65
        irmainelbow = 27
        ilmainwrist = 35
        irmainwrist = 50
        listgroup = [[lmainshoulder,rmainshoulder,lmainelbow,rmainelbow,lmainwrist,rmainwrist],[slmainshoulder,srmainshoulder,slmainelbow,srmainelbow,slmainwrist,srmainwrist],[tlmainshoulder,trmainshoulder,tlmainelbow,trmainelbow,tlmainwrist,trmainwrist],[flmainshoulder,frmainshoulder,flmainelbow,frmainelbow,flmainwrist,frmainwrist],[ilmainshoulder,irmainshoulder,ilmainelbow,irmainelbow,ilmainwrist,irmainwrist]]
        dense = readnode(file_path)
        k = alt(dense)
        if k[0] == True:
            uralt = "คุณอยู่ในระดับ : สวยงาม"
        else:
            minmax = 70
            k = alt(dense)
            if k[0] == True:
                uralt = "คุณอยู่ในระดับ : ถูกต้อง"
            else:
                minmax = 300
                k = alt(dense)
                uralt = "คุณอยู่ในระดับ : ต้องปรับปรุง"
        correctness_move1r = [' ']
        correctness_move1l = [' ']

        correctness_move2r = [' ']
        correctness_move2l = [' ']

        correctness_move3r = [' ']
        correctness_move3l = [' ']

        correctness_move4r = [' ']
        correctness_move4l = [' ']

        correctness_move5r = [' ']
        correctness_move5l = [' ']

        correctness_move6r = [' ']
        correctness_move6l = [' ']

        correctness_move7r = [' ']
        correctness_move7l = [' ']

        correctness_move8r = [' ']
        correctness_move8l = [' ']
        # first move
        if k[6][0][0] > listgroup[0][0]+minmax2:
            correctness_move1r.append('งอเเขนขวาเข้ามาเพิ่ม')
        elif k[6][0][0] < listgroup[0][0]-minmax2:
            correctness_move1r.append('กางเเขนขวาเพิ่มมากขึ้น')

        if k[6][0][2] > listgroup[0][2]+minmax2:
            correctness_move1r.append('หักศอกขวาลงมาเพิ่ม')
        elif k[6][0][2] < listgroup[0][2]-minmax2:
            correctness_move1r.append('หักศอกขวาขึ้นมาเพิ่ม')

        if k[6][0][1] > listgroup[0][1]+minmax2:
            correctness_move1l.append('ดึงเเขนซ้ายกลับมาเพิ่ม')
        elif k[6][0][1] < listgroup[0][1]-minmax2:
            correctness_move1l.append('ดันเเขนซ้ายออกไปเพิ่ม')

        if k[6][0][3] > listgroup[0][3] + minmax2:
                correctness_move1l.append('จีบสูงขึ้นมา')
        elif k[6][0][3] < listgroup[0][3] - minmax2:
                correctness_move1l.append('จีบต่ำลงมา')


        if k[6][0][5] > listgroup[0][5]-minmax2:
            correctness_move1l.append('หักข้อมือซ้ายออกเพิ่ม')
        if k[6][0][5] < listgroup[0][5]-minmax2:
            correctness_move1l.append('หักข้อมือซ้ายเข้าเพิ่ม')

        if k[6][0][4] > listgroup[0][4]-minmax2:
            correctness_move1r.append('หักข้อมือขวาขึ้นมาเพิ่ม')





        #second move


        if k[6][1][1] > listgroup[1][1]+minmax2:
            correctness_move2l.append('จีบซ้ายให้อยู่ระดับเดียวกับมือขวา')
        elif k[6][1][1] < listgroup[1][1]-minmax2:
            correctness_move2l.append('จีบซ้ายให้อยู่ระดับเดียวกับมือขวา')





        #third move
        if k[6][2][0] > listgroup[2][0]+minmax2:
            correctness_move3r.append('ดันเเขนขวาออกเพิ่ม')
        elif k[6][2][0] < listgroup[2][0]-minmax2:
            correctness_move3r.append('ดึงเเขนขวากลับมาเพิ่มขึ้น')
        if k[6][2][1] > listgroup[2][1] + minmax2:
                correctness_move3l.append('กางเเขนซ้ายเพิ่มมากขึ้น')
        elif k[6][2][1] < listgroup[2][1] - minmax2:
                correctness_move3l.append('งอเเขนซ้ายเข้ามาเพิ่ม')
        if k[6][2][3] > listgroup[2][3] + minmax2:
                correctness_move3l.append('หักศอกซ้ายขึ้นเพิ่ม')
        elif k[6][2][3] < listgroup[2][3] - minmax2:
                correctness_move3l.append('หักศอกซ้ายลงเพิ่ม')
        if k[6][2][2] > listgroup[2][2]+minmax2:
            correctness_move3r.append('หมุนศอกขวาขึ้นมากขึ้น')
        elif k[6][2][2] < listgroup[2][2]-minmax2:
            correctness_move3r.append('หมุนศอกขวาลงมากขึ้น')
        if k[6][2][5] < listgroup[2][5]-minmax2:
            correctness_move3l.append('หักข้อมือซ้ายขึ้นเพิ่ม')


        #fourth move
        if k[6][3][0] > listgroup[3][0]+minmax2:
            correctness_move4r.append('จีบขวาให้อยู่ระดับเดียวกับมือซ้าย')
        elif k[6][3][0] < listgroup[3][0]-minmax2:
            correctness_move4r.append('จีบขวาให้อยู่ระดับเดียวกับมือซ้าย')


        #fift move
        if k[6][4][0] > listgroup[4][0]+minmax2:
            correctness_move5r.append('งอเเขนขวาเข้ามาเพิ่ม')
        elif k[6][4][0] < listgroup[4][0]-minmax2:
            correctness_move5r.append('กางเเขนขวาเพิ่มมากขึ้น')

        if k[6][4][2] > listgroup[4][2]+minmax2:
            correctness_move5r.append('หักศอกขวาลงมาเพิ่ม')
        elif k[6][4][2] < listgroup[4][2]-minmax2:
            correctness_move5r.append('หักศอกขวาขึ้นมาเพิ่ม')

        if k[6][4][1] > listgroup[4][1]+minmax2:
            correctness_move5l.append('ดึงเเขนซ้ายกลับมาเพิ่ม')
        elif k[6][4][1] < listgroup[4][1]-minmax2:
            correctness_move5l.append('ดันเเขนซ้ายออกไปเพิ่ม')

        if k[6][4][3] > listgroup[4][3] + minmax2:
                correctness_move5l.append('จีบสูงขึ้นมา')
        elif k[6][4][3] < listgroup[4][3] - minmax2:
                correctness_move5l.append('จีบต่ำลงมา')


        if k[6][4][5] > listgroup[4][5]-minmax2:
            correctness_move5l.append('หักข้อมือซ้ายออกเพิ่ม')
        if k[6][4][5] < listgroup[4][5]-minmax2:
            correctness_move5l.append('หักข้อมือซ้ายเข้าเพิ่ม')

        if k[6][4][4] > listgroup[4][4]-minmax2:
            correctness_move5r.append('หักข้อมือขวาขึ้นมาเพิ่ม')
        c1r = ' '.join(correctness_move1r)
        c1l = ' '.join(correctness_move1l)

        c2r = ' '.join(correctness_move2r)
        c2l = ' '.join(correctness_move2l)

        c3r = ' '.join(correctness_move3r)
        c3l = ' '.join(correctness_move3l)

        c4r = ' '.join(correctness_move4r)
        c4l = ' '.join(correctness_move4l)

        c5r = ' '.join(correctness_move5r)
        c5l = ' '.join(correctness_move5l)

        c6r = ' '.join(correctness_move6r)
        c6l = ' '.join(correctness_move6l)

        c7r = ' '.join(correctness_move7r)
        c7l = ' '.join(correctness_move7l)

        c8r = ' '.join(correctness_move8r)
        c8l = ' '.join(correctness_move8l) 
        result = [uralt, c1l, c1r, c2l, c2r, c3l, c3r, c4l, c4r, c5l, c5r, c6l, c6r, c7l, c7r, c8l, c8r]
        return result
    elif image_id == 4:
        #สอดสร้อย
        uralt = ''
        minmax = 21
        minmax2 = 20

        #firstpic
        lmainshoulder =304
        rmainshoulder = 105
        lmainelbow = 30
        rmainelbow = 70
        lmainwrist = 20
        rmainwrist = 60
        #secondpic
        slmainshoulder = 290
        srmainshoulder = 115
        slmainelbow = 40
        srmainelbow = 98
        slmainwrist = 30
        srmainwrist = 25
        #thirdpic
        tlmainshoulder = 290
        trmainshoulder = 110
        tlmainelbow = 40
        trmainelbow = 98
        tlmainwrist = 30
        trmainwrist = 46

        flmainshoulder = 255
        frmainshoulder = 110
        flmainelbow = 310
        frmainelbow = 310
        flmainwrist = 325
        frmainwrist = 340

        ilmainshoulder = 290
        irmainshoulder = 105
        ilmainelbow = 45
        irmainelbow = 70
        ilmainwrist = 40
        irmainwrist = 50

        listgroup = [[lmainshoulder,rmainshoulder,lmainelbow,rmainelbow,lmainwrist,rmainwrist],[slmainshoulder,srmainshoulder,slmainelbow,srmainelbow,slmainwrist,srmainwrist],[tlmainshoulder,trmainshoulder,tlmainelbow,trmainelbow,tlmainwrist,trmainwrist],[flmainshoulder,frmainshoulder,flmainelbow,frmainelbow,flmainwrist,frmainwrist],[ilmainshoulder,irmainshoulder,ilmainelbow,irmainelbow,ilmainwrist,irmainwrist]]
        dense = readnode(file_path)
        k = alt(dense)

        if k[0] == True:
            uralt = "คุณอยู่ในระดับ : สวยงาม"
        else:
            minmax = 40
            k = alt(dense)
            if k[0] == True:
                uralt = "คุณอยู่ในระดับ : ถูกต้อง"
            else:
                minmax = 300
                k = alt(dense)
                uralt = "คุณอยู่ในระดับ : ต้องปรับปรุง"

        correctness_move1r = [' ']
        correctness_move1l = [' ']

        correctness_move2r = [' ']
        correctness_move2l = [' ']

        correctness_move3r = [' ']
        correctness_move3l = [' ']

        correctness_move4r = [' ']
        correctness_move4l = [' ']

        correctness_move5r = [' ']
        correctness_move5l = [' ']

        correctness_move6r = [' ']
        correctness_move6l = [' ']

        correctness_move7r = [' ']
        correctness_move7l = [' ']

        correctness_move8r = [' ']
        correctness_move8l = [' ']
        # first move
        if k[6][0][0] > listgroup[0][0]+minmax2:
            correctness_move1r.append('งอเเขนขวาเข้ามาเพิ่ม')
        elif k[6][0][0] < listgroup[0][0]-minmax2:
            correctness_move1r.append('กางเเขนขวาเพิ่มมากขึ้น')

        if k[6][0][2] > listgroup[0][2]+minmax2:
            correctness_move1r.append('กางศอกขวาออกมากขึ้น')
        elif k[6][0][2] < listgroup[0][2]-minmax2:
            correctness_move1r.append('งอศอกขวาเข้ามาเพิ่ม')

        if k[6][0][1] > listgroup[0][1] + minmax2:
                correctness_move3l.append('ดึงเเขนซ้ายกลับมา')
        elif k[6][0][1] < listgroup[0][1] - minmax2:
                correctness_move3l.append('ดันเเขนซ้ายไปทางขวาเพิ่ม')

        if k[6][0][3] > listgroup[0][3] + minmax2:
                correctness_move1l.append('จีบต่ำลงไปที่ระดับเอว')
        elif k[6][0][3] < listgroup[0][3] - minmax2:
                correctness_move1l.append('จีบขึ้นมาที่ระดับเอว')





        if k[6][0][4] > listgroup[0][4]-minmax2:
            correctness_move1r.append('หักข้อมือขวาขึ้นมาเพิ่ม')





        #second move


        if k[6][1][1] > listgroup[1][1]+minmax2:
            correctness_move2l.append('กางเเขนซ้ายเพิ่มมากขึ้น')
        elif k[6][1][1] < listgroup[1][1]-minmax2:
            correctness_move2l.append('งอเเขนซ้ายเข้ามาเพิ่ม')

        if k[6][1][3] > listgroup[1][3] + minmax2:
                correctness_move2l.append('งอศอกซ้ายเข้าหาตัวมากขึ้น')
        elif k[6][1][3] < listgroup[1][3] - minmax2:
                correctness_move2l.append('กางศอกซ้ายออกมากขึ้น')


        if k[6][1][5] < listgroup[1][5]-minmax2:
            correctness_move2l.append('หักข้อมือซ้ายขึ้นเพิ่ม')





        #third move
        if k[6][2][0] > listgroup[2][0]+minmax2:
            correctness_move3r.append('ดันเเขนขวาออกเพิ่ม')
        elif k[6][2][0] < listgroup[2][0]-minmax2:
            correctness_move3r.append('ดึงเเขนขวากลับมาเพิ่มขึ้น')
        if k[6][2][1] > listgroup[2][1] + minmax2:
                correctness_move3l.append('กางเเขนซ้ายเพิ่มมากขึ้น')
        elif k[6][2][1] < listgroup[2][1] - minmax2:
                correctness_move3l.append('งอเเขนซ้ายเข้ามาเพิ่ม')
        if k[6][2][3] > listgroup[2][3] + minmax2:
                correctness_move3l.append('งอศอกซ้ายเข้าหาตัวมากขึ้น')
        elif k[6][2][3] < listgroup[2][3] - minmax2:
                correctness_move3l.append('กางศอกซ้ายออกมากขึ้น')
        if k[6][2][2] > listgroup[2][2]+minmax2:
            correctness_move3r.append('จีบสูงขึ้น')
        elif k[6][2][2] < listgroup[2][2]-minmax2:
            correctness_move3r.append('จีบต่ำลงไปที่ระดับเอว')
        if k[6][2][5] < listgroup[2][5]-minmax2:
            correctness_move3l.append('หักข้อมือซ้ายขึ้นเพิ่ม')


        #fourth move

        if k[6][3][0] > listgroup[3][0]+minmax2:
            correctness_move4r.append('งอเเขนขวาเข้ามาเพิ่ม')
        elif k[6][3][0] < listgroup[3][0]-minmax2:
            correctness_move4r.append('กางเเขนขวาเพิ่มมากขึ้น')
        if k[6][3][2] > listgroup[3][2]+minmax2:
            correctness_move4r.append('งอศอกขวาเข้ามาเพิ่ม')
        elif k[6][3][2] < listgroup[3][2]-minmax2:
            correctness_move4r.append('กางศอกขวาออกมากขึ้น')
        if k[6][3][4] < listgroup[3][4] - minmax2:
            correctness_move4r.append('หักข้อมือขวาลงไปเพิ่ม')
        if k[6][3][3] > listgroup[3][3] + minmax2:
                correctness_move4l.append('จีบต่ำลงไปที่ระดับเอว')
        elif k[6][3][3] < listgroup[3][3] - minmax2:
                correctness_move4l.append('จีบขึ้นมาที่ระดับเอว')
        if k[6][3][1] > listgroup[3][1] + minmax2:
                correctness_move4l.append('ดึงเเขนซ้ายกลับมา')
        elif k[6][3][1] < listgroup[3][1] - minmax2:
                correctness_move4l.append('ดันเเขนซ้ายไปทางขวาเพิ่ม')
        #fift move
        if k[6][4][0] > listgroup[4][0]+minmax2:
            correctness_move5r.append('งอเเขนขวาเข้ามาเพิ่ม')
        elif k[6][4][0] < listgroup[4][0]-minmax2:
            correctness_move5r.append('กางเเขนขวาเพิ่มมากขึ้น')

        if k[6][4][2] > listgroup[4][2]+minmax2:
            correctness_move5r.append('กางศอกขวาออกมากขึ้น')
        elif k[6][4][2] < listgroup[4][2]-minmax2:
            correctness_move5r.append('งอศอกขวาเข้ามาเพิ่ม')

        if k[6][4][1] > listgroup[4][1] + minmax2:
                correctness_move5l.append('ดึงเเขนซ้ายกลับมา')
        elif k[6][4][1] < listgroup[4][1] - minmax2:
                correctness_move5l.append('ดันเเขนซ้ายไปทางขวาเพิ่ม')

        if k[6][4][3] > listgroup[4][3] + minmax2:
                correctness_move5l.append('จีบต่ำลงไปที่ระดับเอว')
        elif k[6][4][3] < listgroup[4][3] - minmax2:
                correctness_move5l.append('จีบขึ้นมาที่ระดับเอว')
        c1r = ' '.join(correctness_move1r)
        c1l = ' '.join(correctness_move1l)

        c2r = ' '.join(correctness_move2r)
        c2l = ' '.join(correctness_move2l)

        c3r = ' '.join(correctness_move3r)
        c3l = ' '.join(correctness_move3l)

        c4r = ' '.join(correctness_move4r)
        c4l = ' '.join(correctness_move4l)

        c5r = ' '.join(correctness_move5r)
        c5l = ' '.join(correctness_move5l)

        c6r = ' '.join(correctness_move6r)
        c6l = ' '.join(correctness_move6l)

        c7r = ' '.join(correctness_move7r)
        c7l = ' '.join(correctness_move7l)

        c8r = ' '.join(correctness_move8r)
        c8l = ' '.join(correctness_move8l) 
        result = [uralt, c1l, c1r, c2l, c2r, c3l, c3r, c4l, c4r, c5l, c5r, c6l, c6r, c7l, c7r, c8l, c8r]
        return result
    elif image_id == 5:
        #เฉิดฉิน
        uralt = ''
        minmax = 25
        minmax2 = 20

        #firstpic
        lmainshoulder =273
        rmainshoulder = 90
        lmainelbow = 76
        rmainelbow = 25
        lmainwrist = 340
        rmainwrist = 61
        #secondpic
        slmainshoulder = 275
        srmainshoulder = 80
        slmainelbow = 74
        srmainelbow = 334
        slmainwrist = 330
        srmainwrist = 284
        #thirdpic
        tlmainshoulder = 275
        trmainshoulder = 95
        tlmainelbow = 79
        trmainelbow = 25
        tlmainwrist = 352
        trmainwrist = 49

        flmainshoulder = 260
        frmainshoulder = 70
        flmainelbow = 60
        frmainelbow = 25
        flmainwrist = 30
        frmainwrist = 61

        ilmainshoulder = 275
        irmainshoulder = 70
        ilmainelbow = 62
        irmainelbow = 37
        ilmainwrist = 350
        irmainwrist = 59

        listgroup = [[lmainshoulder,rmainshoulder,lmainelbow,rmainelbow,lmainwrist,rmainwrist],[slmainshoulder,srmainshoulder,slmainelbow,srmainelbow,slmainwrist,srmainwrist],[tlmainshoulder,trmainshoulder,tlmainelbow,trmainelbow,tlmainwrist,trmainwrist],[flmainshoulder,frmainshoulder,flmainelbow,frmainelbow,flmainwrist,frmainwrist],[ilmainshoulder,irmainshoulder,ilmainelbow,irmainelbow,ilmainwrist,irmainwrist]]
        dense = readnode(file_path)
        k = alt(dense)

        if k[0] == True:
            uralt = "คุณอยู่ในระดับ : สวยงาม"
        else:
            minmax = 60
            k = alt(dense)
            if k[0] == True:
                uralt = "คุณอยู่ในระดับ : ถูกต้อง"
            else:
                minmax = 300
                k = alt(dense)
                uralt = "คุณอยู่ในระดับ : ต้องปรับปรุง"
        correctness_move1r = [' ']
        correctness_move1l = [' ']

        correctness_move2r = [' ']
        correctness_move2l = [' ']

        correctness_move3r = [' ']
        correctness_move3l = [' ']

        correctness_move4r = [' ']
        correctness_move4l = [' ']

        correctness_move5r = [' ']
        correctness_move5l = [' ']

        correctness_move6r = [' ']
        correctness_move6l = [' ']

        correctness_move7r = [' ']
        correctness_move7l = [' ']

        correctness_move8r = [' ']
        correctness_move8l = [' ']

        # first move
        if k[6][0][0] > listgroup[0][0]+minmax2:
            correctness_move1r.append('หุบเเขนขวาเข้ามาเพิ่ม')
        elif k[6][0][0] < listgroup[0][0]-minmax2:
            correctness_move1r.append('กางเเขนขวาเพิ่มมากขึ้น')

        if k[6][0][2] > listgroup[0][2]+minmax2:
            correctness_move1r.append('กางศอกขวาออกมาเพิ่ม')
        elif k[6][0][2] < listgroup[0][2]-minmax2:
            correctness_move1r.append('หุบศอกขวาเข้ามาเพิ่่ม')

        if k[6][0][1] > listgroup[0][1]+minmax2:
            correctness_move1l.append('กางเเขนซ้ายขึ้นเพิ่ม')
        elif k[6][0][1] < listgroup[0][1]-minmax2:
            correctness_move1l.append('หุบเเขนซ้ายลงเพิ่ม้')

        if k[6][0][3] > listgroup[0][3] + minmax2:
                correctness_move1l.append('ดันศอกซ้ายไปทางขวามากกว่านี้')
        elif k[6][0][3] < listgroup[0][3] - minmax2:
                correctness_move1l.append('ดึงศอกซ้ายไปทางซ้ายมากกว่านี')




        if k[6][0][4] > listgroup[0][4]-minmax2:
            correctness_move1l.append('หักข้อมือขวาออกไปเพิ่ม')





        #second move



        if k[6][1][1] > listgroup[1][1] + minmax2:
                correctness_move2l.append('กางเเขนซ้ายเพิ่มมากขึ้น')
        elif k[6][1][1] < listgroup[1][1] - minmax2:
                correctness_move2l.append('งอเเขนซ้ายเข้ามาเพิ่ม')
        if k[6][1][3] > listgroup[1][3] + minmax2:
                correctness_move2l.append('งอศอกซ้ายเข้าหาตัวมากขึ้น')
        elif k[6][1][3] < listgroup[1][3] - minmax2:
                correctness_move2l.append('กางศอกซ้ายออกมากขึ้น')

        if k[6][1][5] < listgroup[1][5]-minmax2:
            correctness_move2l.append('หักข้อมือซ้ายขึ้นเพิ่ม')






        #third move
        if k[6][2][0] > listgroup[2][0]+minmax2:
            correctness_move3r.append('ดึงเเขนขวาเข้ามาเพิ่ม')
        elif k[6][2][0] < listgroup[2][0]-minmax2:
            correctness_move3r.append('ดันเเขนขวาออกเพิ่ม')

        if k[6][2][2] > listgroup[2][2]+minmax2:
            correctness_move3r.append('หมุนศอกขวาขึ้นเพิ่ม')
        elif k[6][2][2] < listgroup[2][2]-minmax2:
            correctness_move3r.append('หมุนศอกขวาลงเพิ่ม')

        if k[6][2][1] > listgroup[2][1]+minmax2:
            correctness_move3l.append('กางเเขนซ้ายขึ้นเพิ่ม')
        elif k[6][2][1] < listgroup[2][1]-minmax2:
            correctness_move3l.append('หุบเเขนซ้ายลงเพิ่ม้')

        if k[6][2][3] > listgroup[2][3] + minmax2:
                correctness_move3l.append('หักศอกซ้ายขึ้นเพิ่ม')
        elif k[6][2][3] < listgroup[2][3] - minmax2:
                correctness_move3l.append('หักศอกซ้ายลงเพิ่ม')


        #fourth move
        if k[6][3][0] > listgroup[3][0]+minmax2:
            correctness_move4r.append('หุบเเขนขวาเข้ามาเพิ่ม')
        elif k[6][3][0] < listgroup[3][0]-minmax2:
            correctness_move4r.append('กางเเขนขวาเพิ่มมากขึ้น')

        if k[6][3][2] > listgroup[3][2]+minmax2:
            correctness_move4r.append('กางศอกขวาออกมาเพิ่ม')
        elif k[6][3][2] < listgroup[3][2]-minmax2:
            correctness_move4r.append('หุบศอกขวาเข้ามาเพิ่่ม')

        if k[6][3][1] > listgroup[3][1]+minmax2:
            correctness_move4l.append('กางเเขนซ้ายขึ้นเพิ่ม')
        elif k[6][3][1] < listgroup[3][1]-minmax2:
            correctness_move4l.append('หุบเเขนซ้ายลงเพิ่ม้')

        if k[6][3][3] > listgroup[3][3] + minmax2:
                correctness_move4l.append('ดันศอกซ้ายไปทางขวามากกว่านี้')
        elif k[6][3][3] < listgroup[3][3] - minmax2:
                correctness_move4l.append('ดึงศอกซ้ายไปทางซ้ายมากกว่านี')







        #fift move
        if k[6][4][0] > listgroup[4][0]+minmax2:
            correctness_move5r.append('หุบเเขนขวาเข้ามาเพิ่ม')
        elif k[6][4][0] < listgroup[4][0]-minmax2:
            correctness_move5r.append('กางเเขนขวาเพิ่มมากขึ้น')

        if k[6][4][2] > listgroup[4][2]+minmax2:
            correctness_move5r.append('หุบศอกขวาเข้ามาเพิ่่ม')
        elif k[6][4][2] < listgroup[4][2]-minmax2:
            correctness_move5r.append('กางศอกขวาออกมาเพิ่ม')

        if k[6][4][1] > listgroup[4][1]+minmax2:
            correctness_move5l.append('กางเเขนซ้ายขึ้นเพิ่ม')
        elif k[6][4][1] < listgroup[4][1]-minmax2:
            correctness_move5l.append('หุบเเขนซ้ายลงเพิ่ม้')

        if k[6][4][3] > listgroup[4][3] + minmax2:
                correctness_move5l.append('ดันศอกซ้ายไปทางขวามากกว่านี้')
        elif k[6][4][3] < listgroup[4][3] - minmax2:
                correctness_move5l.append('ดึงศอกซ้ายไปทางซ้ายมากกว่านี')




        if k[6][0][4] > listgroup[0][4]-minmax2:
            correctness_move5r.append('หักข้อมือขวาออกไปเพิ่ม')
        c1r = ' '.join(correctness_move1r)
        c1l = ' '.join(correctness_move1l)

        c2r = ' '.join(correctness_move2r)
        c2l = ' '.join(correctness_move2l)

        c3r = ' '.join(correctness_move3r)
        c3l = ' '.join(correctness_move3l)

        c4r = ' '.join(correctness_move4r)
        c4l = ' '.join(correctness_move4l)

        c5r = ' '.join(correctness_move5r)
        c5l = ' '.join(correctness_move5l)

        c6r = ' '.join(correctness_move6r)
        c6l = ' '.join(correctness_move6l)

        c7r = ' '.join(correctness_move7r)
        c7l = ' '.join(correctness_move7l)

        c8r = ' '.join(correctness_move8r)
        c8l = ' '.join(correctness_move8l) 
        result = [uralt, c1l, c1r, c2l, c2r, c3l, c3r, c4l, c4r, c5l, c5r, c6l, c6r, c7l, c7r, c8l, c8r]
        return result

if __name__ == '__main__':
    with app.app_context():
        db.drop_all()
        db.create_all()
    app.run(debug=True)