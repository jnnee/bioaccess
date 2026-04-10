import os


# 制作CN-Celeb训练数据集列表
def create_cn_celeb_train(list_path,data_path='dataset/'):
    f_train = open(list_path, 'w', encoding='utf-8')
    data_dir = os.path.join(data_path, 'cn_celeb/data')
    dirs = sorted(os.listdir(data_dir))
    for label, d in enumerate(dirs):
        # 跳过测试集
        if label >= 800:continue
        for file in os.listdir(os.path.join(data_dir, d)):
            sound_path = os.path.join(data_dir, d, file).replace('\\', '/')
            f_train.write(f'{sound_path}\t{label}\n')
    f_train.close()

# 制作CN-Celeb验证数据集注册列表    
def create_cn_celeb_enroll(list_path, data_path='dataset/'):
    f_enroll = open(list_path, 'w', encoding='utf-8')
    data_dir = os.path.join(data_path, 'cn_celeb/eval/enroll')
    files = sorted(os.listdir(data_dir))
    for label,file in enumerate(files):
            sound_path = os.path.join(data_dir, file).replace('\\', '/')
            f_enroll.write(f'{sound_path}\t{label}\n')
    f_enroll.close()
# 制作CN-Celeb验证数据集列表    
def create_cn_celeb_test(list_path, data_path='dataset/'):
    f_test = open(list_path, 'w', encoding='utf-8')
    data_dir = os.path.join(data_path, 'cn_celeb/eval/test')
    files = sorted(os.listdir(data_dir))
    for label,file in enumerate(files):
        sound_path = os.path.join(data_dir, file).replace('\\', '/')
        f_test.write(f'{sound_path}\t{label}\n')
    f_test.close()

if __name__ == '__main__':
    create_cn_celeb_train(list_path='dataset/cn_celeb/train_list.txt')
    create_cn_celeb_enroll(list_path='dataset/cn_celeb/enroll_list.txt')
    create_cn_celeb_test(list_path='dataset/cn_celeb/trials_list.txt')
