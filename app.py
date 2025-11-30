import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Cấu hình App
app = Flask(__name__)
app.secret_key = 'KEY_BAO_MAT_CHO_DO_AN' # Để dùng flash message
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///recruitment.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Cấu hình folder upload CV
UPLOAD_FOLDER = 'static/cv_uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Tạo folder nếu chưa có
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

db = SQLAlchemy(app)

# ==========================================
# MODELS (CSDL)
# ==========================================

class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    salary = db.Column(db.String(50))
    posted_date = db.Column(db.DateTime, default=datetime.now)
    applications = db.relationship('Application', backref='job', lazy=True)

class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    candidate_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    cv_filename = db.Column(db.String(200)) # Tên file CV
    apply_date = db.Column(db.DateTime, default=datetime.now)
    status = db.Column(db.String(20), default='Chờ duyệt') # Pending, Interview, Hired, Rejected
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'), nullable=False)

# ==========================================
# ROUTES (CHỨC NĂNG)
# ==========================================

# 1. Trang chủ (Danh sách tin tuyển dụng)
@app.route('/')
def index():
    jobs = Job.query.order_by(Job.posted_date.desc()).all()
    return render_template('index.html', jobs=jobs)

# 2. Xử lý nộp hồ sơ (Có upload file)
@app.route('/apply/<int:job_id>', methods=['POST'])
def apply(job_id):
    name = request.form.get('name')
    email = request.form.get('email')
    file = request.files['cv_file']

    if file:
        filename = file.filename
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        new_app = Application(
            candidate_name=name,
            email=email,
            cv_filename=filename,
            job_id=job_id
        )
        db.session.add(new_app)
        db.session.commit()
        flash('Nộp hồ sơ thành công! HR sẽ sớm liên hệ.', 'success')
    else:
        flash('Vui lòng đính kèm CV!', 'danger')
        
    return redirect(url_for('index'))

# 3. Trang Admin (HR Dashboard)
@app.route('/hr')
def hr_dashboard():
    # Lấy danh sách ứng viên, mới nhất lên đầu
    apps = Application.query.order_by(Application.apply_date.desc()).all()
    return render_template('dashboard.html', apps=apps)

# 4. Cập nhật trạng thái (Core Feature)
@app.route('/update_status/<int:app_id>/<string:new_status>')
def update_status(app_id, new_status):
    app_data = Application.query.get_or_404(app_id)
    app_data.status = new_status
    db.session.commit()
    flash(f'Đã cập nhật trạng thái của {app_data.candidate_name} thành: {new_status}', 'info')
    return redirect(url_for('hr_dashboard'))

# Hàm tạo dữ liệu mẫu (Chạy lần đầu)
def init_db():
    with app.app_context():
        db.create_all()
        if not Job.query.first():
            # Tạo 3 công việc mẫu
            j1 = Job(title="Lập trình viên Backend (Python)", description="Phát triển hệ thống với Flask/Django. Kinh nghiệm 1 năm.", salary="15 - 20 Triệu")
            j2 = Job(title="Thực tập sinh Marketing", description="Hỗ trợ content fanpage, năng động, sáng tạo.", salary="3 - 5 Triệu")
            j3 = Job(title="Chuyên viên Tuyển dụng (HR)", description="Tìm kiếm ứng viên, phỏng vấn sơ bộ.", salary="10 - 12 Triệu")
            db.session.add_all([j1, j2, j3])
            db.session.commit()
            print("Đã khởi tạo dữ liệu mẫu thành công!")

if __name__ == '__main__':
    init_db() # Tự động tạo DB khi chạy
    app.run(debug=True, port=5000)