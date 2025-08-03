"""
File Operations Agent - Handles file manipulation and management tasks
Based on Strands Agents examples with file operation tools
"""

from strands import Agent
from strands_tools import read_file, write_file, list_directory
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# File operations system prompt
FILE_OPERATIONS_SYSTEM_PROMPT = """
You are a file management assistant that helps users organize, manipulate, and analyze files.

Your capabilities include:
1. Reading and analyzing file contents
2. Writing and creating new files
3. Listing directory contents
4. Organizing file structures
5. Finding and filtering files
6. Providing file statistics and summaries

When working with files:
- Always confirm destructive operations before proceeding
- Provide clear summaries of what you've done
- Suggest best practices for file organization
- Be careful with sensitive information
- Use appropriate file formats and extensions

Always be helpful and provide clear explanations of your actions.
"""


class FileOperationsAgent:
    """Agent that handles file operations and management tasks."""
    
    def __init__(self):
        """Initialize the file operations agent with file tools."""
        self.agent = Agent(
            system_prompt=FILE_OPERATIONS_SYSTEM_PROMPT,
            tools=[read_file, write_file, list_directory]
        )
    
    def analyze_directory(self, directory_path: str) -> str:
        """
        Analyze a directory structure and provide insights.
        
        Args:
            directory_path: Path to the directory to analyze
            
        Returns:
            String with directory analysis
        """
        prompt = f"""Analyze the directory structure at: {directory_path}
        
        Please provide:
        1. Overview of the directory contents
        2. File types and their counts
        3. Largest files or directories
        4. Suggestions for organization if applicable
        5. Any potential issues or observations
        
        Use the list_directory tool to explore the structure."""
        
        try:
            response = self.agent(prompt)
            return response
        except Exception as e:
            return f"Error analyzing directory: {str(e)}"
    
    def organize_files(self, directory_path: str, organization_strategy: str = "type") -> str:
        """
        Suggest file organization strategy for a directory.
        
        Args:
            directory_path: Path to the directory to organize
            organization_strategy: Strategy for organization (type, date, size, etc.)
            
        Returns:
            String with organization suggestions
        """
        prompt = f"""Analyze the files in {directory_path} and suggest an organization strategy based on '{organization_strategy}'.
        
        Please:
        1. List the current files and their types
        2. Suggest a folder structure for better organization
        3. Provide specific recommendations for file grouping
        4. Explain the benefits of the proposed organization
        
        Do not actually move files, just provide recommendations."""
        
        try:
            response = self.agent(prompt)
            return response
        except Exception as e:
            return f"Error creating organization plan: {str(e)}"
    
    def create_project_structure(self, project_name: str, project_type: str) -> str:
        """
        Create a standard project directory structure.
        
        Args:
            project_name: Name of the project
            project_type: Type of project (python, node, react, etc.)
            
        Returns:
            String describing the created structure
        """
        prompt = f"""Create a standard directory structure for a {project_type} project named '{project_name}'.
        
        Please:
        1. Create appropriate directories for the project type
        2. Add essential files (README, .gitignore, etc.)  
        3. Include basic configuration files
        4. Provide a summary of what was created
        
        Use the write_file tool to create necessary files and directories."""
        
        try:
            response = self.agent(prompt)
            return response
        except Exception as e:
            return f"Error creating project structure: {str(e)}"
    
    def find_and_summarize(self, directory_path: str, file_pattern: str) -> str:
        """
        Find files matching a pattern and provide summaries.
        
        Args:
            directory_path: Directory to search in
            file_pattern: Pattern to match (e.g., "*.py", "README*")
            
        Returns:
            String with file summaries
        """
        prompt = f"""Find all files in {directory_path} that match the pattern '{file_pattern}' and provide summaries.
        
        For each matching file:
        1. Show the file path and size
        2. Read and summarize the content
        3. Identify the file's purpose
        4. Note any important details
        
        Use list_directory to find files and read_file to analyze content."""
        
        try:
            response = self.agent(prompt)
            return response
        except Exception as e:
            return f"Error finding and summarizing files: {str(e)}"
    
    def create_documentation(self, directory_path: str) -> str:
        """
        Generate documentation for a project directory.
        
        Args:
            directory_path: Path to the project directory
            
        Returns:
            String with generated documentation
        """
        prompt = f"""Analyze the project in {directory_path} and create comprehensive documentation.
        
        Please:
        1. Explore the directory structure
        2. Read key files to understand the project
        3. Create a detailed README.md file
        4. Include setup instructions, usage examples, and file descriptions
        5. Generate any additional documentation files needed
        
        Use the file tools to explore and create documentation."""
        
        try:
            response = self.agent(prompt)
            return response
        except Exception as e:
            return f"Error creating documentation: {str(e)}"


def main():
    """Example usage of the file operations agent."""
    print("📁 Strands File Operations Agent Demo")
    print("=" * 50)
    
    # Create the file operations agent
    file_agent = FileOperationsAgent()
    
    # Example directory (current directory)
    current_dir = "."
    
    print(f"\n📋 Analyzing current directory: {current_dir}")
    print("-" * 40)
    
    # Analyze current directory
    analysis = file_agent.analyze_directory(current_dir)
    print(analysis[:500] + "..." if len(analysis) > 500 else analysis)
    
    input("\nPress Enter to continue to organization suggestions...")
    
    print(f"\n🗂️  Organization suggestions for: {current_dir}")
    print("-" * 40)
    
    # Get organization suggestions
    organization = file_agent.organize_files(current_dir, "type")
    print(organization[:500] + "..." if len(organization) > 500 else organization)
    
    input("\nPress Enter to continue to Python file analysis...")
    
    print(f"\n🐍 Finding and summarizing Python files:")
    print("-" * 40)
    
    # Find and summarize Python files
    python_summary = file_agent.find_and_summarize(current_dir, "*.py")
    print(python_summary[:500] + "..." if len(python_summary) > 500 else python_summary)
    
    print("\n✅ File Operations Agent Demo Complete!")


if __name__ == "__main__":
    main()
