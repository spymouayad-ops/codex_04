import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = 'codex_secret_encryption_key_04'

# إعداد قاعدة البيانات التلقائية SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///codex_portfolio.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# بناء جدول قاعدة البيانات للتحكم بالبطاقات والموديلز
class PortfolioCard(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    section_type = db.Column(db.String(50), unique=True, nullable=False) # معرف فريد للقسم بالإنجليزية
    icon = db.Column(db.String(10), nullable=False)                       # الأيقونة التعبيرية
    title = db.Column(db.String(100), nullable=False)                     # العنوان الرئيسي في الكارت
    description = db.Column(db.Text, nullable=False)                     # وصف الكارت المختصر
    modal_title = db.Column(db.String(150), nullable=False)               # عنوان المودال عند الفتح
    modal_content = db.Column(db.Text, nullable=False)                    # محتوى المودال التفصيلي الكامل

# بناء قاعدة البيانات وحقن البيانات الأساسية لموقعك تلقائياً في أول تشغيل
with app.app_context():
    db.create_all()
    if PortfolioCard.query.count() == 0:
        default_cards = [
            PortfolioCard(section_type='about', icon='👨‍💻', title='عني', description='مطور ويب متخصص في بناء حلول رقمية متكاملة...', modal_title='عني - التفاصيل الكاملة', modal_content='مرحباً! أنا مطور ويب مستقل وشغوف بخلق حلول رقمية متكاملة تترجم أحلام أصحاب المشاريع...'),
            PortfolioCard(section_type='reviews', icon='⭐', title='آراء العملاء', description='آراء صادقة من عملاء حقيقيين عملوا معنا...', modal_title='آراء عملائنا', modal_content='<strong>صاحب مطعم 911 Food:</strong> "التطبيق غيّر طريقة عملنا بشكل كامل..."'),
            PortfolioCard(section_type='services', icon='🛠️', title='الخدمات', description='مواقع تجارية احترافية، لوحات تحكم ذكية...', modal_title='خدماتنا المتخصصة', modal_content='<strong>🌐 مواقع تجارية احترافية:</strong> مواقع سريعة وجذابة مصممة خصيصاً لهوية عملك...'),
            PortfolioCard(section_type='solutions', icon='💡', title='الحلول', description='حلول مدروسة بعناية لكل مشكلة تواجهها عملك...', modal_title='الحلول التي نقدمها', modal_content='<strong>✅ مشكلة استقبال الطلبات:</strong> نوفر لك موقع تفاعلي يسمح للزبائن بتصفح المنيو والطلب مباشرة...'),
            PortfolioCard(section_type='portfolio', icon='🎨', title='أمثلة أعمالنا', description='معرض أعمال يعكس خبرتنا وإبداعنا. مشاريع حقيقية...', modal_title='معرض أعمالنا', modal_content='<strong>🍕 مشروع 911 Food:</strong> نظام طلب طعام متكامل يتضمن موقع تفاعلي للزبائن ولوحة تحكم احترافية...')
        ]
        db.session.bulk_save_objects(default_cards)
        db.session.commit()

# مسار عرض الموقع الرئيسي للزوار (يقرأ ديناميكياً من قاعدة البيانات)
@app.route('/')
def index():
    cards = PortfolioCard.query.all()
    return render_template('codex-portfolio.html', cards=cards)

# --- نظام الإدارة المحمي (Admin Panel Routes) ---

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        # يمكنك تغيير اسم المستخدم وكلمة المرور الخاصة بك من هنا
        if username == 'admin' and password == 'Codex04':
            session['admin_logged'] = True
            return redirect(url_for('admin_dashboard'))
        flash('خطأ في اسم المستخدم أو كلمة المرور!', 'danger')
    return '''
    <html dir="rtl"><body style="background:#0f0f0f; color:white; font-family:sans-serif; text-align:center; padding-top:10%;">
        <form method="post" style="display:inline-block; background:#1a1a1a; padding:30px; border-radius:10px; border:1px solid #6b21a8;">
            <h2>تسجيل دخول لوحة التحكم | CODEX</h2><br>
            <input type="text" name="username" placeholder="اسم المستخدم" style="padding:10px; width:250px; border-radius:5px; border:1px solid #333; background:#0f0f0f; color:white;" required><br><br>
            <input type="password" name="password" placeholder="كلمة المرور" style="padding:10px; width:250px; border-radius:5px; border:1px solid #333; background:#0f0f0f; color:white;" required><br><br>
            <button type="submit" style="background:#9333ea; color:white; padding:10px 20px; border:none; border-radius:5px; cursor:pointer; font-weight:bold;">دخول</button>
        </form>
    </body></html>
    '''

@app.route('/admin')
@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin_logged'):
        return redirect(url_for('admin_login'))
    cards = PortfolioCard.query.all()
    return render_template('admin.html', cards=cards)

@app.route('/admin/add', methods=['GET', 'POST'])
def add_card():
    if not session.get('admin_logged'):
        return redirect(url_for('admin_login'))
    if request.method == 'POST':
        new_card = PortfolioCard(
            section_type=request.form.get('section_type'),
            icon=request.form.get('icon'),
            title=request.form.get('title'),
            description=request.form.get('description'),
            modal_title=request.form.get('modal_title'),
            modal_content=request.form.get('modal_content')
        )
        db.session.add(new_card)
        db.session.commit()
        return redirect(url_for('admin_dashboard'))
    return render_template('add.html')

@app.route('/admin/edit/<int:id>', methods=['GET', 'POST'])
def edit_card(id):
    if not session.get('admin_logged'):
        return redirect(url_for('admin_login'))
    card = PortfolioCard.query.get_or_404(id)
    if request.method == 'POST':
        card.icon = request.form.get('icon')
        card.title = request.form.get('title')
        card.description = request.form.get('description')
        card.modal_title = request.form.get('modal_title')
        card.modal_content = request.form.get('modal_content')
        db.session.commit()
        return redirect(url_for('admin_dashboard'))
    return render_template('edit.html', card=card)

@app.route('/admin/delete/<int:id>')
def delete_card(id):
    if not session.get('admin_logged'):
        return redirect(url_for('admin_login'))
    card = PortfolioCard.query.get_or_404(id)
    db.session.delete(card)
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged', None)
    return redirect(url_for('admin_login'))

if __name__ == '__main__':
    app.run(debug=True)