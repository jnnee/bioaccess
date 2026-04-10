def delete_user_from_txt(filename, username):
    # 读取所有行
    with open(filename, "r") as f:
        lines = f.readlines()
    
    # 过滤目标用户
    new_lines = [line for line in lines if not line.startswith(f"{username}:")]
    
    # 重新写入
    with open(filename, "w") as f:
        f.writelines(new_lines)

# 使用示例
delete_user_from_txt("user.txt", "lihao")
