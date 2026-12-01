"""Free learning directory, offline generator using reviewed official links."""
from pathlib import Path
import html,json
R=Path(__file__).resolve().parents[1]
A=R/'assets/software-hub'
CATS={'network':('الشبكات','Networking'),'games':('تطوير الألعاب','Game development'),'design':('التصميم وإمكانية الوصول','Design & accessibility'),'ai':('الذكاء الاصطناعي','Artificial intelligence'),'programming':('البرمجة','Programming'),'web':('تطوير الويب','Web development'),'mobile':('تطبيقات الجوال','Mobile development'),'linux':('لينكس والأنظمة','Linux & systems'),'devops':('Git وDevOps','Git & DevOps'),'cloud':('الحوسبة السحابية','Cloud computing'),'data':('البيانات وقواعد البيانات','Data & databases'),'security':('الأمن السيبراني','Cybersecurity')}
def esc(s):return html.escape(str(s),quote=True)
def records():
 return json.loads((A/'courses-seed.json').read_text(encoding='utf8'))
CATS.update({'office':('الإنتاجية المكتبية','Office productivity'),'iot':('إنترنت الأشياء والروبوتات','IoT & robotics'),'engineering':('التصميم الهندسي','Engineering design'),'management':('إدارة المشاريع التقنية','Technology project management')})
CATS['games']=('الألعاب والتلعيب','Games & gamification')
def render(lang):
 from learning_courses import render as render_learning
 return render_learning(lang)
