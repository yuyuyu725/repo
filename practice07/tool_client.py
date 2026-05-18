import os
import json
import http.client
import ssl
from urllib.parse import urlparse
import sys
import stat
import time
import subprocess

# 读取.env文件
def load_env():
    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    if not os.path.exists(env_path):
        print(f"错误：{env_path} 文件不存在，请从 env.example 复制并填写正确参数")
        exit(1)
    
    with open(env_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                key, value = line.split('=', 1)
                os.environ[key] = value

# 工具函数1：列出某个目录下的文件（包括基本属性、大小等信息）
def list_files(directory):
    try:
        files = []
        for item in os.listdir(directory):
            item_path = os.path.join(directory, item)
            stat_info = os.stat(item_path)
            files.append({
                "name": item,
                "path": item_path,
                "size": stat_info.st_size,
                "mode": stat.filemode(stat_info.st_mode),
                "mtime": stat_info.st_mtime
            })
        return json.dumps({"status": "success", "data": files}, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数2：修改某个目录下某个文件的名字
def rename_file(directory, old_name, new_name):
    try:
        old_path = os.path.join(directory, old_name)
        new_path = os.path.join(directory, new_name)
        os.rename(old_path, new_path)
        return json.dumps({"status": "success", "message": f"文件已重命名为 {new_name}"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数3：删除某个目录下的某个文件
def delete_file(directory, file_name):
    try:
        file_path = os.path.join(directory, file_name)
        os.remove(file_path)
        return json.dumps({"status": "success", "message": "文件已删除"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数4：在某个目录下新建1个文件，并且写入内容
def create_file(directory, file_name, content):
    try:
        file_path = os.path.join(directory, file_name)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return json.dumps({"status": "success", "message": "文件已创建"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数5：读取某个目录下的某个文件的内容
def read_file(directory, file_name):
    try:
        file_path = os.path.join(directory, file_name)
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return json.dumps({"status": "success", "data": content}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数6：访问网页并返回内容
def fetch_webpage(url):
    try:
        url = url.strip('`')
        parsed_url = urlparse(url)
        host = parsed_url.netloc
        from urllib.parse import quote
        path = parsed_url.path if parsed_url.path else '/'
        path = quote(path, safe='/')
        if parsed_url.query:
            path += '?' + parsed_url.query
        protocol = parsed_url.scheme
        
        if protocol == 'https':
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            conn = http.client.HTTPSConnection(host, context=context)
        else:
            conn = http.client.HTTPConnection(host)
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        conn.request('GET', path, headers=headers)
        response = conn.getresponse()
        content = response.read().decode('utf-8', errors='replace')
        
        max_content_length = 100000
        if len(content) > max_content_length:
            content = content[:max_content_length] + "\n... (内容已截断)"
        
        return json.dumps({"status": "success", "data": content}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数7：搜索聊天历史
def search_chat_history(query):
    try:
        log_path = "/Users/atfa/Desktop/实验报告/log.txt"
        if not os.path.exists(log_path):
            return json.dumps({"status": "error", "message": "聊天历史文件不存在"}, ensure_ascii=False)
        
        with open(log_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        search_prompt = f"用户查询: {query}\n\n聊天历史记录:\n{content}\n\n请根据聊天历史回答用户的问题，重点关注与查询相关的信息。"
        
        return json.dumps({"status": "success", "data": search_prompt}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 工具函数8：访问AnythingLLM文档仓库
def anythingllm_query(message):
    try:
        api_key = os.getenv('ANYTHINGLLM_API_KEY')
        workspace_slug = os.getenv('ANYTHINGLLM_WORKSPACE_SLUG')
        
        if not api_key or not workspace_slug:
            return json.dumps({"status": "error", "message": "请在.env文件中配置ANYTHINGLLM_API_KEY和ANYTHINGLLM_WORKSPACE_SLUG"}, ensure_ascii=False)
        
        url = f"http://localhost:3001/api/v1/workspace/{workspace_slug}/chat"
        
        payload = json.dumps({
            "message": message
        })
        
        curl_command = [
            "curl",
            "-X", "POST",
            url,
            "-H", f"Authorization: Bearer {api_key}",
            "-H", "Content-Type: application/json",
            "-d", payload
        ]
        
        result = subprocess.run(
            curl_command,
            capture_output=True,
            text=True,
            encoding='utf-8'
        )
        
        if result.returncode != 0:
            return json.dumps({"status": "error", "message": f"curl命令执行失败: {result.stderr}"}, ensure_ascii=False)
        
        try:
            response_data = json.loads(result.stdout)
            return json.dumps({"status": "success", "data": response_data}, ensure_ascii=False)
        except json.JSONDecodeError:
            return json.dumps({"status": "error", "message": f"响应解析失败: {result.stdout}"}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False)

# 技能管理函数1：列出可用技能
def list_available_skills():
    skills = []
    skills_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.agents', 'skills')
    
    if not os.path.exists(skills_dir):
        print(f"警告：技能目录 {skills_dir} 不存在")
        return skills
    
    try:
        for skill_dir in os.listdir(skills_dir):
            skill_dir_path = os.path.join(skills_dir, skill_dir)
            
            if not os.path.isdir(skill_dir_path):
                continue
            
            skill_file_path = os.path.join(skill_dir_path, 'SKILL.md')
            
            if not os.path.exists(skill_file_path):
                continue
            
            with open(skill_file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if content.startswith('---'):
                end_index = content.find('---', 3)
                if end_index != -1:
                    front_matter = content[3:end_index].strip()
                    
                    name = ''
                    description = ''
                    
                    for line in front_matter.split('\n'):
                        line = line.strip()
                        if line.startswith('name:'):
                            name = line[5:].strip()
                        elif line.startswith('description:'):
                            description = line[12:].strip()
                    
                    if name:
                        skills.append({
                            "name": name,
                            "description": description
                        })
        
        return skills
    except Exception as e:
        print(f"读取技能列表时发生错误: {str(e)}")
        return skills

# 技能管理函数2：加载技能正文内容
def load_skill_content(skill_name):
    skills_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.agents', 'skills')
    
    try:
        for skill_dir in os.listdir(skills_dir):
            skill_dir_path = os.path.join(skills_dir, skill_dir)
            
            if not os.path.isdir(skill_dir_path):
                continue
            
            skill_file_path = os.path.join(skill_dir_path, 'SKILL.md')
            
            if not os.path.exists(skill_file_path):
                continue
            
            with open(skill_file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if content.startswith('---'):
                end_index = content.find('---', 3)
                if end_index != -1:
                    front_matter = content[3:end_index].strip()
                    
                    name = ''
                    for line in front_matter.split('\n'):
                        line = line.strip()
                        if line.startswith('name:'):
                            name = line[5:].strip()
                            break
                    
                    if name == skill_name:
                        content_body = content[end_index + 3:].strip()
                        return content_body
        
        return None
    except Exception as e:
        print(f"加载技能内容时发生错误: {str(e)}")
        return None

# 调用LLM API（非流式，用于工具调用）
def call_llm(messages, tools=None):
    base_url = os.getenv('BASE_URL')
    model = os.getenv('MODEL')
    api_key = os.getenv('API_KEY')
    
    if not all([base_url, model, api_key]):
        print("错误：请在.env文件中配置BASE_URL、MODEL和API_KEY")
        exit(1)
    
    parsed_url = urlparse(base_url)
    host = parsed_url.netloc
    path = parsed_url.path.rstrip('/') + '/chat/completions'
    protocol = parsed_url.scheme
    
    data = {
        "model": model,
        "messages": messages,
        "temperature": float(os.getenv('TEMPERATURE', '0.7')),
        "max_tokens": int(os.getenv('MAX_TOKENS', '8192'))
    }
    
    if tools:
        data["tools"] = tools
        data["tool_choice"] = "auto"
    
    if protocol == 'https':
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        conn = http.client.HTTPSConnection(host, context=context)
    else:
        conn = http.client.HTTPConnection(host)
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }
    
    try:
        conn.request('POST', path, json.dumps(data), headers)
        response = conn.getresponse()
        response_content = response.read().decode()
        
        try:
            response_data = json.loads(response_content)
        except json.JSONDecodeError:
            if response.status == 200:
                return response_content
            else:
                print(f"API错误: {response_content}")
                return None
        
        if response.status == 200:
            return response_data
        else:
            if isinstance(response_data, dict):
                error_info = response_data.get('error', {})
                if isinstance(error_info, dict):
                    error_message = error_info.get('message', '未知错误')
                else:
                    error_message = str(error_info)
            else:
                error_message = str(response_data)
            print(f"API错误: {error_message}")
            return None
    finally:
        conn.close()

# 流式调用LLM API（用于普通对话）
def stream_llm(messages):
    base_url = os.getenv('BASE_URL')
    model = os.getenv('MODEL')
    api_key = os.getenv('API_KEY')
    
    if not all([base_url, model, api_key]):
        print("错误：请在.env文件中配置BASE_URL、MODEL和API_KEY")
        exit(1)
    
    parsed_url = urlparse(base_url)
    host = parsed_url.netloc
    path = parsed_url.path.rstrip('/') + '/chat/completions'
    protocol = parsed_url.scheme
    
    data = {
        "model": model,
        "messages": messages,
        "temperature": float(os.getenv('TEMPERATURE', '0.7')),
        "max_tokens": int(os.getenv('MAX_TOKENS', '8192')),
        "stream": True
    }
    
    if protocol == 'https':
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        conn = http.client.HTTPSConnection(host, context=context)
    else:
        conn = http.client.HTTPConnection(host)
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }
    
    full_response = ""
    
    try:
        conn.request('POST', path, json.dumps(data), headers)
        response = conn.getresponse()
        
        buffer = ""
        while True:
            chunk = response.read(1024)
            if not chunk:
                break
            
            buffer += chunk.decode('utf-8', errors='replace')
            
            while '\n' in buffer:
                line, buffer = buffer.split('\n', 1)
                line = line.strip()
                
                if line.startswith('data: '):
                    data_str = line[6:]
                    if data_str == '[DONE]':
                        return full_response
                    
                    try:
                        response_data = json.loads(data_str)
                        if response_data.get('choices'):
                            delta = response_data['choices'][0].get('delta', {})
                            content = delta.get('content', '')
                            if content:
                                try:
                                    print(content, end='', flush=True)
                                except UnicodeEncodeError:
                                    print(content.encode('gbk', errors='replace').decode('gbk'), end='', flush=True)
                                full_response += content
                    except json.JSONDecodeError:
                        pass
        
        return full_response
    except Exception as e:
        print(f"请求异常: {str(e)}")
        return None
    finally:
        conn.close()

# 总结聊天历史
def summarize_chat_history(chat_history):
    try:
        history_text = "\n".join([f"{msg['role']}: {msg.get('content', '')}" for msg in chat_history])
        
        summary_prompt = f"""请对以下聊天历史进行总结，保留关键信息：

{history_text}

总结要求：
1. 简洁明了，不超过300字
2. 保留用户的核心需求和问题
3. 保留已解决的问题和方案
4. 使用中文进行总结
"""
        
        summary_messages = [
            {"role": "system", "content": "你是一个聊天历史总结助手，请用简洁的语言总结聊天内容。"},
            {"role": "user", "content": summary_prompt}
        ]
        
        print("\n[聊天历史已总结]")
        return [{"role": "system", "content": f"聊天历史总结：{stream_llm(summary_messages)}"}]
    except Exception as e:
        print(f"总结聊天历史时发生错误: {str(e)}")
        return chat_history

# 提取关键信息（5W原则）
def extract_key_info(chat_history):
    try:
        history_text = "\n".join([f"{msg['role']}: {msg.get('content', '')}" for msg in chat_history])
        
        extract_prompt = f"""请根据以下聊天历史，按照5W原则提取关键信息：

聊天历史：
{history_text}

提取要求：
- What: 用户做了什么？
- Who: 涉及哪些人或角色？
- When: 什么时间？
- Where: 在什么地点或平台？
- Why: 用户的目的或动机是什么？

输出格式：
What: ...
Who: ...
When: ...
Where: ...
Why: ...
"""
        
        extract_messages = [
            {"role": "system", "content": "你是一个信息提取助手，请按照5W原则提取关键信息。"},
            {"role": "user", "content": extract_prompt}
        ]
        
        print("\n[关键信息提取]")
        stream_llm(extract_messages)
        print("\n")
    except Exception as e:
        print(f"提取关键信息时发生错误: {str(e)}")

# 工具执行函数
def execute_tool_call(tool_call):
    function_name = tool_call.get('function', {}).get('name')
    arguments = tool_call.get('function', {}).get('arguments', {})
    
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except json.JSONDecodeError:
            arguments = {}
    
    if function_name == 'list_directory':
        path = arguments.get('path', '.')
        return list_files(path)
    elif function_name == 'rename_file':
        directory = arguments.get('directory', '.')
        old_name = arguments.get('old_name', '')
        new_name = arguments.get('new_name', '')
        return rename_file(directory, old_name, new_name)
    elif function_name == 'delete_file':
        directory = arguments.get('directory', '.')
        file_name = arguments.get('file_name', '')
        return delete_file(directory, file_name)
    elif function_name == 'create_file':
        directory = arguments.get('directory', '.')
        file_name = arguments.get('file_name', '')
        content = arguments.get('content', '')
        return create_file(directory, file_name, content)
    elif function_name == 'read_file':
        directory = arguments.get('directory', '.')
        file_name = arguments.get('file_name', '')
        return read_file(directory, file_name)
    elif function_name == 'fetch_webpage':
        url = arguments.get('url', '')
        return fetch_webpage(url)
    elif function_name == 'search_chat_history':
        query = arguments.get('query', '')
        return search_chat_history(query)
    elif function_name == 'anythingllm_query':
        message = arguments.get('message', '')
        return anythingllm_query(message)
    else:
        return json.dumps({"status": "error", "message": f"未知工具: {function_name}"}, ensure_ascii=False)

# 直接工具执行函数（用于链式调用）
def execute_direct_tool(tool_name, arguments):
    if tool_name == 'list_directory':
        path = arguments.get('path', '.')
        return list_files(path)
    elif tool_name == 'rename_file':
        directory = arguments.get('directory', '.')
        old_name = arguments.get('old_name', '')
        new_name = arguments.get('new_name', '')
        return rename_file(directory, old_name, new_name)
    elif tool_name == 'delete_file':
        directory = arguments.get('directory', '.')
        file_name = arguments.get('file_name', '')
        return delete_file(directory, file_name)
    elif tool_name == 'create_file':
        directory = arguments.get('directory', '.')
        file_name = arguments.get('file_name', '')
        content = arguments.get('content', '')
        return create_file(directory, file_name, content)
    elif tool_name == 'read_file':
        directory = arguments.get('directory', '.')
        file_name = arguments.get('file_name', '')
        return read_file(directory, file_name)
    elif tool_name == 'fetch_webpage':
        url = arguments.get('url', '')
        return fetch_webpage(url)
    elif tool_name == 'search_chat_history':
        query = arguments.get('query', '')
        return search_chat_history(query)
    elif tool_name == 'anythingllm_query':
        message = arguments.get('message', '')
        return anythingllm_query(message)
    else:
        return json.dumps({"status": "error", "message": f"未知工具: {tool_name}"}, ensure_ascii=False)

# 定义工具列表
tools = [
    {
        "type": "function",
        "function": {
            "name": "list_directory",
            "description": "列出指定目录下的所有文件和子目录，包括文件属性和大小信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "要列出的目录路径，默认为当前目录"
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "rename_file",
            "description": "修改指定目录下某个文件的名字",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "文件所在的目录路径"
                    },
                    "old_name": {
                        "type": "string",
                        "description": "文件原来的名字"
                    },
                    "new_name": {
                        "type": "string",
                        "description": "文件新的名字"
                    }
                },
                "required": ["directory", "old_name", "new_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_file",
            "description": "删除指定目录下的某个文件",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "文件所在的目录路径"
                    },
                    "file_name": {
                        "type": "string",
                        "description": "要删除的文件名称"
                    }
                },
                "required": ["directory", "file_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_file",
            "description": "在指定目录下创建新文件并写入内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "要创建文件的目录路径"
                    },
                    "file_name": {
                        "type": "string",
                        "description": "要创建的文件名称"
                    },
                    "content": {
                        "type": "string",
                        "description": "要写入文件的内容"
                    }
                },
                "required": ["directory", "file_name", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取指定目录下某个文件的内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "文件所在的目录路径"
                    },
                    "file_name": {
                        "type": "string",
                        "description": "要读取的文件名称"
                    }
                },
                "required": ["directory", "file_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "fetch_webpage",
            "description": "访问指定URL并返回网页内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "要访问的网页URL"
                    }
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_chat_history",
            "description": "搜索聊天历史记录，查找与查询相关的信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索查询词"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "anythingllm_query",
            "description": "访问AnythingLLM文档仓库，查询知识库内容",
            "parameters": {
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "要查询的内容"
                    }
                },
                "required": ["message"]
            }
        }
    }
]

# 链式调用上下文管理器
class ChainedCallContext:
    """
    链式调用上下文管理器，用于在多个工具调用之间传递数据和状态
    """
    
    def __init__(self, max_iterations=3, max_result_length=2000):
        self.max_iterations = max_iterations
        self.current_iteration = 0
        self.call_history = []
        self.variables = {}
        self.user_request = ""
        self.final_answer = None
        self.max_result_length = max_result_length  # 工具结果最大存储长度
    
    def reset(self):
        """重置上下文状态"""
        self.current_iteration = 0
        self.call_history = []
        self.variables = {}
        self.user_request = ""
        self.final_answer = None
    
    def add_tool_call(self, tool_name, arguments, result):
        """记录工具调用和结果，对结果进行截断以避免超过上下文限制"""
        # 截断结果，只保留前 max_result_length 个字符
        truncated_result = result[:self.max_result_length]
        if len(result) > self.max_result_length:
            truncated_result += "..."
        
        self.call_history.append({
            "iteration": self.current_iteration,
            "tool_name": tool_name,
            "arguments": arguments,
            "result": truncated_result,
            "full_result": result,  # 保留完整结果供后续处理使用
            "timestamp": time.time()
        })
    
    def get_history_summary(self):
        """获取工具调用历史摘要"""
        if not self.call_history:
            return "暂无工具调用历史"
        
        summary = []
        for call in self.call_history:
            summary.append(f"步骤 {call['iteration']+1}: 调用工具 '{call['tool_name']}'，参数: {json.dumps(call['arguments'], ensure_ascii=False)}，结果: {call['result'][:100]}...")
        
        return "\n".join(summary)
    
    def set_variable(self, name, value):
        """设置中间变量"""
        self.variables[name] = value
    
    def get_variable(self, name, default=None):
        """获取中间变量"""
        return self.variables.get(name, default)
    
    def has_more_iterations(self):
        """检查是否还有剩余迭代次数"""
        return self.current_iteration < self.max_iterations
    
    def increment_iteration(self):
        """增加迭代次数"""
        self.current_iteration += 1

# 构建分析提示词函数
def build_analysis_prompt(context):
    """
    构建分析提示词，包含用户请求、工具调用历史和决策规则
    """
    # 获取工具名称列表（不包含详细参数），减少提示词长度
    tool_names = [tool['function']['name'] for tool in tools]
    tool_names_str = ", ".join(tool_names)
    
    prompt = f"""你是一个智能工具调用决策助手。

## 用户请求
{context.user_request}

## 已执行步骤
{context.get_history_summary()}

## 可用工具
{tool_names_str}

## 中间变量
{json.dumps(context.variables, ensure_ascii=False)}

## 决策规则
1. 分析用户请求和已执行步骤，判断是否需要继续调用工具
2. 如果已有足够信息可以直接回答用户，选择完成任务
3. 如果需要更多信息，选择调用合适的工具
4. 工具调用可以链式进行，前一个工具的输出可作为后一个工具的输入
5. 最多调用{context.max_iterations}次工具

## 输出格式
完成任务：{{"done": true, "answer": "最终回答内容"}}
继续调用：{{"done": false, "tool_call": {{"name": "工具名称", "arguments": {{"参数名": "参数值"}}}}}}

请决策。
"""
    
    return prompt

# 链式调用执行函数
def execute_chained_tool_call(user_request, context=None):
    """
    执行链式工具调用的完整流程
    """
    if context is None:
        context = ChainedCallContext(max_iterations=3)
    
    context.reset()
    context.user_request = user_request
    
    # 系统提示词
    system_prompt = """你是一个智能工具调用决策助手，具备链式工具调用能力。

## 链式调用规则
1. 工具调用可以顺序依赖：前一个工具的输出可以作为后一个工具的输入参数
2. 根据中间结果自主决定下一步操作：
   - 如果当前信息足够回答用户，直接总结回答
   - 如果需要更多信息，继续调用相关工具
3. 上下文变量：可以通过 set_variable 存储中间结果供后续步骤使用
4. 最多进行3轮工具调用，避免无限循环

## 链式调用示例
示例1：用户请求"创建一个名为test.txt的文件，内容为Hello，然后读取它"
- 步骤1：调用 create_file，参数：directory=".", file_name="test.txt", content="Hello"
- 步骤2：调用 read_file，参数：directory=".", file_name="test.txt"
- 步骤3：总结结果给用户

示例2：用户请求"查看当前目录有哪些文件，然后读取第一个文件"
- 步骤1：调用 list_directory，参数：path="."
- 步骤2：分析返回结果，获取第一个文件名
- 步骤3：调用 read_file，参数：directory=".", file_name="第一个文件名"
- 步骤4：总结结果给用户

## JSON输出格式
完成任务：
{"done": true, "answer": "最终回答内容"}

继续调用：
{"done": false, "tool_call": {"name": "工具名称", "arguments": {"参数名": "参数值"}}}
"""
    
    try:
        while context.has_more_iterations():
            context.increment_iteration()
            print(f"\n[链式调用 第 {context.current_iteration}/{context.max_iterations} 轮]")
            
            # 构建分析提示词
            analysis_prompt = build_analysis_prompt(context)
            
            # 构建消息列表
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": analysis_prompt}
            ]
            
            # 调用LLM决策
            print("正在分析...")
            response = call_llm(messages)
            
            if not response:
                print("LLM调用失败")
                break
            
            # 解析响应
            if isinstance(response, dict):
                choice = response.get('choices', [{}])[0]
                message = choice.get('message', {})
                content = message.get('content', '')
            else:
                content = response
            
            # 尝试解析JSON响应
            try:
                # 清理可能的markdown代码块标记
                clean_content = content.strip()
                if clean_content.startswith('```json'):
                    clean_content = clean_content[7:]  # 移除 ```json
                if clean_content.startswith('```'):
                    clean_content = clean_content[3:]  # 移除 ```
                if clean_content.endswith('```'):
                    clean_content = clean_content[:-3]  # 移除结尾的 ```
                clean_content = clean_content.strip()
                
                decision = json.loads(clean_content)
            except json.JSONDecodeError:
                print(f"无法解析LLM响应为JSON: {content}")
                # 尝试从tool_calls格式解析
                if isinstance(response, dict):
                    choice = response.get('choices', [{}])[0]
                    message = choice.get('message', {})
                    if message.get('tool_calls'):
                        tool_call = message['tool_calls'][0]
                        decision = {
                            "done": False,
                            "tool_call": {
                                "name": tool_call['function']['name'],
                                "arguments": tool_call['function'].get('arguments', {})
                            }
                        }
                    else:
                        # 直接作为完成回答
                        decision = {"done": True, "answer": content}
                else:
                    decision = {"done": True, "answer": content}
            
            # 处理决策
            if decision.get('done'):
                # 如果有工具调用历史，获取完整结果进行总结
                if context.call_history:
                    last_call = context.call_history[-1]
                    full_result = last_call.get('full_result', '')
                    if full_result:
                        try:
                            result_data = json.loads(full_result)
                            if result_data.get('status') == 'success' and 'data' in result_data:
                                # 使用完整数据进行总结
                                summary_prompt = f"""请总结以下内容：

{result_data['data']}

总结要求：
1. 简洁明了，不超过300字
2. 提取关键信息
3. 使用中文进行总结
"""
                                summary_messages = [
                                    {"role": "system", "content": "你是一个内容总结助手，请用简洁的语言总结内容。"},
                                    {"role": "user", "content": summary_prompt}
                                ]
                                print("正在总结内容...")
                                final_summary = stream_llm(summary_messages)
                                context.final_answer = final_summary if final_summary else decision.get('answer', '')
                            else:
                                context.final_answer = decision.get('answer', '')
                        except json.JSONDecodeError:
                            context.final_answer = decision.get('answer', '')
                    else:
                        context.final_answer = decision.get('answer', '')
                else:
                    context.final_answer = decision.get('answer', '')
                
                print(f"\n[任务完成] {context.final_answer}")
                return context.final_answer
            else:
                tool_call_info = decision.get('tool_call', {})
                tool_name = tool_call_info.get('name', '')
                arguments = tool_call_info.get('arguments', {})
                
                if not tool_name:
                    print("无效的工具调用决策")
                    break
                
                # 执行工具
                print(f"正在调用工具: {tool_name}")
                print(f"参数: {json.dumps(arguments, ensure_ascii=False)}")
                
                result = execute_direct_tool(tool_name, arguments)
                print(f"工具执行结果: {result[:200]}...")
                
                # 记录到上下文
                context.add_tool_call(tool_name, arguments, result)
                
                # 尝试从结果中提取有用信息存入变量
                try:
                    result_data = json.loads(result)
                    if result_data.get('status') == 'success' and 'data' in result_data:
                        context.set_variable(f"last_tool_result", result_data['data'])
                except json.JSONDecodeError:
                    pass
        
        # 如果循环结束仍未完成，总结当前结果
        if not context.final_answer:
            summary = f"已执行 {context.current_iteration} 轮工具调用，以下是执行结果：\n{context.get_history_summary()}"
            context.final_answer = summary
            print(f"\n[已达到最大迭代次数] {summary}")
            return context.final_answer
    
    except Exception as e:
        print(f"链式调用执行过程中发生错误: {str(e)}")
        return f"执行失败: {str(e)}"

# 主函数
def main():
    load_env()
    
    available_skills = list_available_skills()
    skills_json = json.dumps({"skills": available_skills}, ensure_ascii=False, indent=2)
    
    system_prompt = f"""你是一个智能助手，具有以下专业技能：

{skills_json}

这些技能是你天生具备的能力，不需要调用任何工具即可使用。

当用户请求涉及某个技能时：
1. 识别用户需要使用的技能
2. 根据技能描述理解其功能
3. 直接使用该技能为用户提供服务

例如，如果用户说"帮我写一个五一节的放假通知"：
- 识别需要使用"放假通知"技能
- 根据描述，该技能需要：放假起止日期、假期名称、通知对象、附加信息（调休安排、安全提示、值班要求）
- 询问用户获取必要信息，然后生成格式规范的正式放假通知

请直接使用你的技能为用户提供服务，不要说你无法使用某个技能或工具。
"""
    
    chat_history = []
    chat_rounds = 0
    chained_context = ChainedCallContext(max_iterations=3)
    
    print("=== LLM 链式工具调用助手 ===")
    print("输入消息开始聊天，按 Ctrl+C 退出")
    print("输入 /chain 命令可启用链式工具调用模式")
    print("可用技能:", [skill["name"] for skill in available_skills])
    print("=" * 40)
    
    try:
        while True:
            user_input = input("你: ")
            
            # 检查是否使用链式调用模式
            if user_input.strip().startswith('/chain'):
                chained_request = user_input.strip()[7:].strip()
                if chained_request:
                    print(f"助手: 正在执行链式工具调用...")
                    result = execute_chained_tool_call(chained_request, chained_context)
                    chat_history.append({"role": "user", "content": user_input})
                    chat_history.append({"role": "assistant", "content": result})
                else:
                    print("请输入链式调用的请求内容，如: /chain 创建一个文件并读取它")
                continue
            
            # 检查是否需要搜索聊天历史
            if user_input.startswith('/search') or '查找聊天历史' in user_input or '搜索聊天' in user_input:
                if user_input.startswith('/search'):
                    query = user_input[7:].strip()
                else:
                    query = user_input
                
                tool_result = search_chat_history(query)
                result_data = json.loads(tool_result)
                if result_data.get('status') == 'success':
                    search_prompt = result_data.get('data', '')
                    search_messages = [
                        {"role": "system", "content": "你是一个聊天历史查询助手，需要根据聊天历史回答用户的问题。"},
                        {"role": "user", "content": search_prompt}
                    ]
                    print("助手: ", end='', flush=True)
                    search_response = stream_llm(search_messages)
                    if search_response:
                        chat_history.append({"role": "user", "content": user_input})
                        chat_history.append({"role": "assistant", "content": search_response})
                else:
                    print("助手: ", end='', flush=True)
                    print(result_data.get('message', '搜索失败'))
                    chat_history.append({"role": "user", "content": user_input})
                    chat_history.append({"role": "assistant", "content": result_data.get('message', '搜索失败')})
            else:
                chat_history.append({"role": "user", "content": user_input})
                chat_rounds += 1
                
                history_length = sum(len(msg.get('content', '')) for msg in chat_history)
                actual_rounds = len([msg for msg in chat_history if msg['role'] in ['user', 'assistant']])
                
                if actual_rounds > 5 or history_length > 3000:
                    print("正在总结聊天历史...")
                    chat_history = summarize_chat_history(chat_history)
                
                if chat_rounds % 5 == 0:
                    print("正在提取关键信息...")
                    extract_key_info(chat_history)
                
                skill_to_use = None
                for skill in available_skills:
                    skill_name = skill["name"]
                    if (skill_name in user_input or 
                        any(keyword in user_input for keyword in skill_name.split())):
                        skill_to_use = skill["name"]
                        print(f"检测到需要使用技能: {skill_to_use}")
                        break
                
                messages = []
                messages.append({"role": "system", "content": system_prompt})
                
                if skill_to_use:
                    skill_content = load_skill_content(skill_to_use)
                    if skill_content:
                        skill_prompt = f"""当前需要使用技能: {skill_to_use}

技能详细内容:
{skill_content}

请根据以上技能内容处理用户请求。
"""
                        messages.append({"role": "system", "content": skill_prompt})
                
                messages.extend(chat_history)
                
                print("助手: ", end='', flush=True)
                
                try:
                    response = call_llm(messages, tools)
                    
                    if not response:
                        print("请求失败")
                        continue
                except Exception as e:
                    print(f"请求异常: {str(e)}")
                    continue
                
                if isinstance(response, dict):
                    choice = response.get('choices', [{}])[0]
                    message = choice.get('message', {})
                    
                    if message.get('tool_calls'):
                        for tool_call in message.get('tool_calls', []):
                            tool_result = execute_tool_call(tool_call)
                            
                            chat_history.append({
                                "role": "tool",
                                "tool_call_id": tool_call.get('id'),
                                "name": tool_call.get('function', {}).get('name'),
                                "content": tool_result
                            })
                        
                        final_messages = []
                        final_messages.append({"role": "system", "content": system_prompt})
                        final_messages.extend(chat_history)
                        final_response = stream_llm(final_messages)
                        if final_response:
                            chat_history.append({"role": "assistant", "content": final_response})
                    else:
                        content = message.get('content', '')
                        print(content)
                        chat_history.append(message)
                elif isinstance(response, str):
                    print(response)
                    chat_history.append({"role": "assistant", "content": response})

    except KeyboardInterrupt:
        print("\n\n感谢使用！再见！")
        exit(0)

if __name__ == "__main__":
    main()
