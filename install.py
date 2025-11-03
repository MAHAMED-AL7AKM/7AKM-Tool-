#!/usr/bin/env python3
"""
برنامج التثبيت للأداة
"""

import os
import sys
import subprocess
from pathlib import Path

def install_dependencies():
    """تثبيت المتطلبات"""
    print("📦 جاري تثبيت المتطلبات...")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ تم تثبيت المتطلبات بنجاح!")
    except subprocess.CalledProcessError:
        print("❌ فشل تثبيت المتطلبات")
        sys.exit(1)

def setup_permissions():
    """إعداد الصلاحيات"""
    print("🔧 جاري إعداد الصلاحيات...")
    
    try:
        # جعل الملفات قابلة للتنفيذ
        os.chmod('interactive_crypto.py', 0o755)
        os.chmod('install.py', 0o755)
        
        print("✅ تم إعداد الصلاحيات بنجاح!")
    except Exception as e:
        print(f"❌ فشل إعداد الصلاحيات: {e}")

def create_symlink():
    """إنشاء اختصار للأداة"""
    print("🔗 جاري إنشاء اختصار...")
    
    try:
        # إنشاء اختصار في المسار المحلي
        script_path = os.path.abspath('interactive_crypto.py')
        symlink_path = '/data/data/com.termux/files/usr/bin/crypto-tool'
        
        if os.path.exists(symlink_path):
            os.remove(symlink_path)
        
        os.symlink(script_path, symlink_path)
        print("✅ تم إنشاء الاختصار بنجاح!")
        print(f"🎯 يمكنك الآن استخدام: crypto-tool")
    except Exception as e:
        print(f"⚠️  لم يتم إنشاء الاختصار: {e}")

def main():
    """الدالة الرئيسية للتثبيت"""
    print("🚀 بدء تثبيت أداة التشفير...")
    
    # التحقق من أننا في Termux
    if not os.path.exists('/data/data/com.termux/files/usr'):
        print("⚠️  يبدو أنك لست في بيئة Termux")
        print("📱 للتشغيل الأمثل، نوصي باستخدام Termux")
    
    install_dependencies()
    setup_permissions()
    create_symlink()
    
    print("\n🎉 تم التثبيت بنجاح!")
    print("\n📚 طريقة التشغيل:")
    print("  تشغيل الأداة: crypto-tool")
    print("  أو: python interactive_crypto.py")

if __name__ == "__main__":
    main()