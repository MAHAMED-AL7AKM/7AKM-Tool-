#!/usr/bin/env python3
"""
أداة تشفير الملفات مع واجهة تفاعلية
تم التطوير بواسطة [اسمك]
"""

import os
import sys
import json
from pathlib import Path
import pickle
from interactive_crypto_core import AdvancedFileCrypto, CryptoCLI

class InteractiveCrypto:
    def __init__(self):
        self.crypto = AdvancedFileCrypto()
        self.cli = CryptoCLI()
        self.history_file = "crypto_history.json"
        self.favorites_file = "favorites.pkl"
        
    def clear_screen(self):
        """مسح الشاشة"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display_banner(self):
        """عرض الشعار الرائع"""
        self.clear_screen()
        
        banner = r"""
_________  _____   ____  __.  _____   
\______  \/  _  \ |    |/ _| /     \  
    /    /  /_\  \|      <  /  \ /  \ 
   /    /    |    \    |  \/    Y    \
  /____/\____|__  /____|__ \____|__  /
                \/        \/       \/ 
        """
        
        print("\033[1;36m" + banner + "\033[0m")
        
        info_line = f"🚀 الإصدار {self.crypto.version} | 👨‍💻 المطور: {self.crypto.author}"
        print("\033[1;33m" + "=" * 60 + "\033[0m")
        print("\033[1;32m" + info_line.center(60) + "\033[0m")
        print("\033[1;33m" + "=" * 60 + "\033[0m")
        print()
    
    def display_menu(self, title, options):
        """عرض قائمة اختيارات"""
        self.display_banner()
        
        print(f"\033[1;35m📋 {title}\033[0m")
        print("\033[1;34m" + "=" * 50 + "\033[0m")
        
        for key, value in options.items():
            color = "\033[1;33m" if key in ["1", "2", "3"] else "\033[1;36m"
            print(f"  {color}{key}. {value['label']}\033[0m")
        
        print("\033[1;34m" + "=" * 50 + "\033[0m")
        return input("\033[1;32m👉 اختر رقم الخيار: \033[0m")
    
    def get_files_list(self, directory="."):
        """الحصول على قائمة الملفات في المجلد"""
        current_dir = Path(directory)
        files = []
        folders = []
        
        for item in current_dir.iterdir():
            if item.is_file() and not item.name.startswith('.'):
                files.append(item)
            elif item.is_dir() and not item.name.startswith('.'):
                folders.append(item)
        
        return sorted(folders) + sorted(files)
    
    def select_file_interactive(self, title="اختر ملف أو مجلد"):
        """واجهة اختيار الملف تفاعلياً"""
        current_dir = Path(".")
        
        while True:
            items = self.get_files_list(current_dir)
            
            self.display_banner()
            
            print(f"\033[1;35m📁 {title}\033[0m")
            print(f"\033[1;36m📂 المسار الحالي: {current_dir}\033[0m")
            print("\033[1;34m" + "=" * 60 + "\033[0m")
            
            index = 1
            options = {}
            
            if current_dir != Path("."):
                print(f"  \033[1;33m{index}. 📁 .. (رجوع)\033[0m")
                options[str(index)] = {"type": "parent", "path": current_dir.parent}
                index += 1
            
            for item in items:
                icon = "📁" if item.is_dir() else "📄"
                size = ""
                if item.is_file():
                    size = f" ({item.stat().st_size // 1024} KB)" if item.stat().st_size > 1024 else f" ({item.stat().st_size} bytes)"
                
                color = "\033[1;32m" if item.is_dir() else "\033[1;37m"
                print(f"  {color}{index}. {icon} {item.name}{size}\033[0m")
                options[str(index)] = {"type": "dir" if item.is_dir() else "file", "path": item}
                index += 1
            
            print("\033[1;34m" + "=" * 60 + "\033[0m")
            print(" \033[1;31m0. 🏠 العودة للقائمة الرئيسية\033[0m")
            print("\033[1;34m" + "=" * 60 + "\033[0m")
            
            choice = input("\033[1;32m👉 اختر رقم الملف/المجلد: \033[0m")
            
            if choice == "0":
                return None
            
            if choice in options:
                selected = options[choice]
                if selected["type"] == "parent":
                    current_dir = selected["path"]
                elif selected["type"] == "dir":
                    current_dir = selected["path"]
                else:
                    return selected["path"]
            else:
                input("\033[1;31m❌ اختيار غير صحيح! اضغط Enter للمحاولة again...\033[0m")
    
    def encrypt_flow(self):
        """سير عمل التشفير التفاعلي"""
        target = self.select_file_interactive("اختر الملف أو المجلد المراد تشفيره")
        if not target:
            return
        
        options = {
            "1": {"label": "🔒 تشفير عادي", "secure_delete": False},
            "2": {"label": "🔒🗑️ تشفير مع حذف آمن للملف الأصلي", "secure_delete": True}
        }
        
        choice = self.display_menu("خيارات التشفير", options)
        
        if choice not in options:
            return
        
        password = self.cli.get_password(confirm=True)
        if not password:
            return
        
        print(f"\n\033[1;33m🔄 جاري تشفير: {target.name}\033[0m")
        
        if target.is_file():
            output_file = target.with_suffix(target.suffix + '.encrypted')
            result = self.crypto.encrypt_file(str(target), str(output_file), password)
        else:
            output_file = target.with_suffix('.encrypted')
            result = self.crypto.encrypt_folder(str(target), str(output_file), password)
        
        if result['status'] == 'success':
            print("\033[1;32m✅ تم التشفير بنجاح!\033[0m")
            print(f"\033[1;36m📁 الملف الناتج: {result['output_file']}\033[0m")
            
            if options[choice]['secure_delete']:
                print("\033[1;33m🗑️ جاري الحذف الآمن...\033[0m")
                if self.crypto.secure_delete(str(target)):
                    print("\033[1;32m✅ تم الحذف الآمن للملف الأصلي\033[0m")
                else:
                    print("\033[1;31m⚠️ فشل الحذف الآمن\033[0m")
            
            self.save_to_history({
                'operation': 'encrypt',
                'input': str(target),
                'output': result['output_file'],
                'timestamp': self.get_timestamp()
            })
            
        else:
            print(f"\033[1;31m❌ فشل التشفير: {result['message']}\033[0m")
        
        input("\n\033[1;35m🎯 اضغط Enter للمتابعة...\033[0m")
    
    def decrypt_flow(self):
        """سير عمل فك التشفير التفاعلي"""
        target = self.select_file_interactive("اختر الملف المشفر لفك التشفير")
        if not target:
            return
        
        if not (target.suffix in ['.encrypted', '.crypto']):
            print("\033[1;31m❌ هذا الملف لا يبدو مشفراً!\033[0m")
            input("\033[1;35mاضغط Enter للمتابعة...\033[0m")
            return
        
        password = self.cli.get_password()
        if not password:
            return
        
        print(f"\n\033[1;33m🔄 جاري فك تشفير: {target.name}\033[0m")
        
        if target.suffix == '.encrypted':
            output_name = target.name.replace('.encrypted', '.decrypted')
        else:
            output_name = target.name + '.decrypted'
        
        output_path = target.parent / output_name
        
        result = self.crypto.decrypt_file(str(target), str(output_path), password)
        if result['status'] != 'success':
            result = self.crypto.decrypt_folder(str(target), str(output_path), password)
        
        if result['status'] == 'success':
            print("\033[1;32m✅ تم فك التشفير بنجاح!\033[0m")
            print(f"\033[1;36m📁 الملف الناتج: {result.get('output_file', result.get('output_folder', 'N/A'))}\033[0m")
            
            self.save_to_history({
                'operation': 'decrypt',
                'input': str(target),
                'output': result.get('output_file', result.get('output_folder', 'N/A')),
                'timestamp': self.get_timestamp()
            })
        else:
            print(f"\033[1;31m❌ فشل فك التشفير: {result['message']}\033[0m")
        
        input("\n\033[1;35m🎯 اضغط Enter للمتابعة...\033[0m")
    
    def checksum_flow(self):
        """سير عمل الـchecksum التفاعلي"""
        target = self.select_file_interactive("اختر الملف للتحقق منه")
        if not target:
            return
        
        if not target.is_file():
            print("\033[1;31m❌ يجب اختيار ملف وليس مجلد!\033[0m")
            input("\033[1;35mاضغط Enter للمتابعة...\033[0m")
            return
        
        algorithms = {
            "1": {"label": "🔐 SHA256 (موصى به)", "algo": "sha256"},
            "2": {"label": "🔑 MD5", "algo": "md5"},
            "3": {"label": "🔒 SHA1", "algo": "sha1"},
            "4": {"label": "🔏 SHA512", "algo": "sha512"}
        }
        
        choice = self.display_menu("اختر خوارزمية الـChecksum", algorithms)
        
        if choice not in algorithms:
            return
        
        checksum = self.crypto.generate_checksum(str(target), algorithms[choice]['algo'])
        
        print(f"\n\033[1;35m🔍 {algorithms[choice]['label']} لـ {target.name}:\033[0m")
        print("\033[1;34m" + "=" * 70 + "\033[0m")
        print(f"\033[1;36m{checksum}\033[0m")
        print("\033[1;34m" + "=" * 70 + "\033[0m")
        
        input("\n\033[1;35m🎯 اضغط Enter للمتابعة...\033[0m")
    
    def batch_encrypt_flow(self):
        """تشفير مجموعة ملفات دفعة واحدة"""
        print("\n\033[1;33m🔄 وضع تشفير المجموعات\033[0m")
        print("\033[1;36mاختر المجلد الذي يحتوي على الملفات المراد تشفيرها:\033[0m")
        
        folder = self.select_file_interactive("اختر المجلد")
        if not folder or not folder.is_dir():
            return
        
        files = [f for f in folder.iterdir() if f.is_file()]
        
        if not files:
            print("\033[1;31m❌ لا توجد ملفات في هذا المجلد!\033[0m")
            input("\033[1;35mاضغط Enter للمتابعة...\033[0m")
            return
        
        self.display_banner()
        
        print("\033[1;35m📄 الملفات الموجودة في المجلد:\033[0m")
        for i, file in enumerate(files, 1):
            print(f"  \033[1;37m{i}. {file.name}\033[0m")
        
        print("\n\033[1;33mخيارات:\033[0m")
        print("  \033[1;32m1. 🔒 تشفير جميع الملفات\033[0m")
        print("  \033[1;36m2. 🔒 اختيار ملفات محددة\033[0m")
        print("  \033[1;31m3. ↩️ الرجوع\033[0m")
        
        choice = input("\033[1;32m👉 اختر الخيار: \033[0m")
        
        if choice == "1":
            selected_files = files
        elif choice == "2":
            selected_files = self.select_multiple_files(files)
        else:
            return
        
        if not selected_files:
            return
        
        password = self.cli.get_password(confirm=True)
        if not password:
            return
        
        success_count = 0
        for file in selected_files:
            print(f"\033[1;33m🔒 جاري تشفير: {file.name}\033[0m")
            output_file = file.with_suffix(file.suffix + '.encrypted')
            result = self.crypto.encrypt_file(str(file), str(output_file), password)
            
            if result['status'] == 'success':
                print(f"\033[1;32m✅ تم: {file.name}\033[0m")
                success_count += 1
            else:
                print(f"\033[1;31m❌ فشل: {file.name} - {result['message']}\033[0m")
        
        print(f"\n\033[1;32m🎉 تم تشفير {success_count} من أصل {len(selected_files)} ملف بنجاح!\033[0m")
        input("\033[1;35mاضغط Enter للمتابعة...\033[0m")
    
    def select_multiple_files(self, files):
        """اختيار عدة ملفات من قائمة"""
        selected = []
        
        while True:
            self.display_banner()
            print("\033[1;35m📋 اختيار الملفات (اضغط 0 للإنهاء)\033[0m")
            print("\033[1;34m" + "=" * 50 + "\033[0m")
            
            for i, file in enumerate(files, 1):
                marker = "✅" if file in selected else "  "
                color = "\033[1;32m" if file in selected else "\033[1;37m"
                print(f"  {color}{marker} {i}. {file.name}\033[0m")
            
            print("\033[1;34m" + "=" * 50 + "\033[0m")
            print(f"\033[1;36m📊 المحدد: {len(selected)} ملف\033[0m")
            print("\033[1;34m" + "=" * 50 + "\033[0m")
            
            choice = input("\033[1;32m👉 اختر رقم الملف (0 للإنهاء): \033[0m")
            
            if choice == "0":
                break
            
            try:
                index = int(choice) - 1
                if 0 <= index < len(files):
                    if files[index] in selected:
                        selected.remove(files[index])
                    else:
                        selected.append(files[index])
            except ValueError:
                pass
        
        return selected
    
    def save_to_history(self, record):
        """حفظ العملية في السجل"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    history = json.load(f)
            else:
                history = []
            
            history.append(record)
            
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"\033[1;31m⚠️ فشل حفظ السجل: {e}\033[0m")
    
    def get_timestamp(self):
        """الحصول على الطابع الزمني"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def show_history(self):
        """عرض سجل العمليات"""
        try:
            if not os.path.exists(self.history_file):
                print("\033[1;33m📝 لا توجد عمليات سابقة!\033[0m")
                input("\033[1;35mاضغط Enter للمتابعة...\033[0m")
                return
            
            with open(self.history_file, 'r', encoding='utf-8') as f:
                history = json.load(f)
            
            self.display_banner()
            
            print("\033[1;35m📝 سجل العمليات\033[0m")
            print("\033[1;34m" + "=" * 80 + "\033[0m")
            
            for i, record in enumerate(reversed(history[-10:]), 1):
                op_icon = "🔒" if record['operation'] == 'encrypt' else "🔓"
                color = "\033[1;32m" if record['operation'] == 'encrypt' else "\033[1;36m"
                print(f"{color}{i}. {op_icon} {record['operation']} - {record['input']}\033[0m")
                print(f"   \033[1;33m⏰ {record['timestamp']}\033[0m")
                print(f"   \033[1;37m📁 الناتج: {record.get('output', 'N/A')}\033[0m")
                print("\033[1;34m" + "-" * 40 + "\033[0m")
            
            input("\n\033[1;35m🎯 اضغط Enter للمتابعة...\033[0m")
            
        except Exception as e:
            print(f"\033[1;31m❌ فشل تحميل السجل: {e}\033[0m")
            input("\033[1;35mاضغط Enter للمتابعة...\033[0m")
    
    def main_menu(self):
        """القائمة الرئيسية"""
        while True:
            menu_options = {
                "1": {"label": "🔒 تشفير ملف/مجلد"},
                "2": {"label": "🔓 فك تشفير ملف"},
                "3": {"label": "🔍 إنشاء Checksum"},
                "4": {"label": "🔄 تشفير مجموعة ملفات"},
                "5": {"label": "📝 عرض سجل العمليات"},
                "6": {"label": "📚 المساعدة"},
                "0": {"label": "🚪 خروج"}
            }
            
            choice = self.display_menu("القائمة الرئيسية", menu_options)
            
            if choice == "1":
                self.encrypt_flow()
            elif choice == "2":
                self.decrypt_flow()
            elif choice == "3":
                self.checksum_flow()
            elif choice == "4":
                self.batch_encrypt_flow()
            elif choice == "5":
                self.show_history()
            elif choice == "6":
                self.show_help()
            elif choice == "0":
                print("\n\033[1;32m👋 مع السلامة!\033[0m")
                break
            else:
                input("\033[1;31m❌ اختيار غير صحيح! اضغط Enter للمحاولة again...\033[0m")
    
    def show_help(self):
        """عرض المساعدة"""
        self.display_banner()
        
        print("""
\033[1;35m📚 دليل الاستخدام:\033[0m

\033[1;32m🔒 تشفير ملف/مجلد\033[0m:
   - اختر الملف أو المجلد من القائمة
   - اختر خيار التشفير
   - أدخل كلمة مرور قوية
   - سيتم إنشاء ملف مشفر بنفس الاسم مع إضافة .encrypted

\033[1;36m🔓 فك التشفير\033[0m:
   - اختر الملف المشفر (.encrypted)
   - أدخل نفس كلمة المرور المستخدمة في التشفير
   - سيتم استعادة الملف الأصلي

\033[1;33m🔍 الـChecksum\033[0m:
   -用于 التحقق من سلامة الملفات
   - اختر الخوارزمية المناسبة (SHA256 موصى به)

\033[1;34m🔄 تشفير المجموعات\033[0m:
   - لتشفير عدة ملفات مرة واحدة
   - اختر المجلد ثم حدد الملفات المراد تشفيرها

\033[1;31m📝 نصائح الأمان\033[0m:
   - استخدم كلمات مرور قوية (8 أحرف على الأقل)
   - احفظ كلمة المرور في مكان آمن
   - اختبر فك التشفير قبل حذف الملفات الأصلية
   - استخدم الحذف الآمن للبيانات الحساسة
        """)
        
        input("\n\033[1;35m🎯 اضغط Enter للمتابعة...\033[0m")

def main():
    """الدالة الرئيسية"""
    try:
        app = InteractiveCrypto()
        app.main_menu()
    except KeyboardInterrupt:
        print("\n\n\033[1;31m👋 تم إيقاف البرنامج بواسطة المستخدم\033[0m")
    except Exception as e:
        print(f"\n\033[1;31m❌ خطأ غير متوقع: {e}\033[0m")
        input("\033[1;35mاضغط Enter للخروج...\033[0m")

if __name__ == "__main__":
    main()