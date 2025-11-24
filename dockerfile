# 第一階段：構建基礎映像
FROM ubuntu:24.04
# 設置環境變數
ENV UBUNTU_HOME=/home/ubuntu \
    PASSWORD="22601576" \
    DEBIAN_FRONTEND=noninteractive \
    TZ=Asia/Taipei \
    LANG=zh_TW.UTF8 \
    LC_ALL=zh_TW.UTF8 \
    LANGUAGE=zh_TW.UTF8

# 配置時區和本地化設置
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && \
    echo $TZ > /etc/timezone && \
    apt-get update && \
    apt-get install -y --no-install-recommends tzdata locales && \
    dpkg-reconfigure --frontend noninteractive tzdata && \
    locale-gen zh_TW.UTF-8 && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# 安裝必要的依賴包
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    build-essential \
    wget \
    curl \
    ca-certificates \
    libssl-dev \
    libcurl4-openssl-dev && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# 安裝 sudo、Docker 客戶端和 jq
RUN apt-get update && apt-get install -y sudo docker.io jq && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# 安裝 Python 3.10
RUN apt-get update && \
    apt-get install -y software-properties-common && \
    add-apt-repository ppa:deadsnakes/ppa && \
    apt-get update && \
    apt-get install -y python3.10 python3.10-dev python3.10-distutils python3-gst-1.0 python3-pybind11 && \
    wget https://bootstrap.pypa.io/get-pip.py && \
    python3.10 get-pip.py && \
    ln -s /usr/bin/python3.10 /usr/local/bin/python && \
    rm get-pip.py

# 安裝 Node.js 18.x 與 npm
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash - && \
    sudo apt-get install -y nodejs && \
    node -v && npm -v

# 創建或修改用戶 ubuntu
RUN id -u ubuntu &>/dev/null || useradd -m -s /bin/bash ubuntu && \
    echo "ubuntu:22601576" | chpasswd

# 創建目錄和文件，確保目標存在
RUN mkdir -p ${UBUNTU_HOME} && \
    touch ${UBUNTU_HOME}/.bashrc

# 配置用戶環境
RUN echo 'export LANGUAGE="zh_TW.UTF-8"' >> ${UBUNTU_HOME}/.bashrc && \
    echo 'export LANG="zh_TW.UTF-8"' >> ${UBUNTU_HOME}/.bashrc && \
    echo 'export LC_ALL="zh_TW.UTF-8"' >> ${UBUNTU_HOME}/.bashrc && \
    chown ubuntu:ubuntu -R ${UBUNTU_HOME}

# 配置 npm 全局安裝設置
RUN mkdir -p ${UBUNTU_HOME}/.npm-global && \
    chown ubuntu:ubuntu ${UBUNTU_HOME}/.npm-global && \
    echo 'export PATH=~/.npm-global/bin:$PATH' >> ${UBUNTU_HOME}/.bashrc

# 設置工作目錄
WORKDIR $UBUNTU_HOME

# 添加 ubuntu 用戶到 sudo 和 docker 群組
RUN usermod -aG sudo,docker ubuntu && \
    echo "ubuntu ALL=(ALL) NOPASSWD:ALL" >> /etc/sudoers

# 切換到 ubuntu 用戶
USER ubuntu

# 配置 npm 使用全局目錄
RUN npm config set prefix '~/.npm-global'

# 安裝 Claude Code (使用官方推薦的 Native Install)
RUN curl -fsSL https://claude.ai/install.sh | bash && \
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> ${UBUNTU_HOME}/.bashrc

# 創建專案目錄
RUN mkdir -p ${UBUNTU_HOME}/workspace/enterprise_travel_agent

# 複製整個專案到容器內
COPY --chown=ubuntu:ubuntu . ${UBUNTU_HOME}/workspace/enterprise_travel_agent/

# 設置工作目錄為專案目錄
WORKDIR ${UBUNTU_HOME}/workspace/enterprise_travel_agent

# 安裝 Python 依賴包（如果 requirements.txt 存在）
RUN if [ -f requirements.txt ]; then python -m pip install --no-cache-dir -r requirements.txt; fi

CMD ["/bin/bash"]
