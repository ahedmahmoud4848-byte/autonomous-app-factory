import platform
import shutil
import sys

def check_env():
    total, used, free = shutil.disk_usage(".")
    free_gb = free // (2**30)
    py_ver = sys.version.split()[0]
    is_ready = sys.version_info >= (3, 8) and free_gb >= 1

    print("--- تقرير جاهزية البيئة ---")
    print(f"نظام التشغيل: {platform.system()} {platform.release()}")
    print(f"إصدار بايثون: {py_ver}")
    print(f"المساحة المتوفرة: {free_gb} GB")
    print(f"الحالة: {'جاهزة تماماً' if is_ready else 'غير جاهزة (تحقق من المتطلبات)'}")

if __name__ == "__main__":
    check_env()
