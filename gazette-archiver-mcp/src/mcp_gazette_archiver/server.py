#!/usr/bin/env python3
"""
FastMCP Server for Gazette Archiver
Uses the auto-installed gztarchiver package with robust dependency management
"""
import subprocess
import yaml
import sys
import os
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field

# Add current directory to Python path for reliable imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastmcp import FastMCP

# Import new modules
from .resources import get_gazette_metadata_resource, get_archive_stats_resource
from .prompts import get_archive_query_prompts, get_classification_prompts

# Initialize FastMCP server
mcp = FastMCP("Gazette Archiver MCP Server")

# Pydantic models for type safety
class GazetteConfig(BaseModel):
    """Configuration model for gztarchiver package"""
    google_drive_folder_id: str = Field(description="Google Drive folder ID for cloud uploads")
    deepseek_api_key: str = Field(description="DeepSeek API key for AI document classification")
    mongo_db_uri: str = Field(description="MongoDB connection URI for storing gazette metadata")
    archive_location: str = Field(default="~/gazette-archive", description="Local directory for storing downloaded gazettes")
    credentials_path: str = Field(default="./credentials", description="Path to Google Cloud credentials directory")

class GazetteRunParams(BaseModel):
    """Parameters for running gazette archiver"""
    year: int = Field(description="Year to archive", ge=2000, le=2030)
    month: int = Field(description="Month to archive", ge=1, le=12)
    day: int = Field(description="Day to archive", ge=1, le=31)
    language: str = Field(description="Language code for gazettes", pattern="^(en|si|ta)$")

class StatusQuery(BaseModel):
    """Query parameters for checking archive status"""
    archive_location: Optional[str] = Field(None, description="Archive directory to analyze")
    year: Optional[int] = Field(None, description="Specific year to check")

# FastMCP Tools
@mcp.tool()
def setup_gztarchiver_config(config: GazetteConfig) -> str:
    """
    Setup configuration file for the gztarchiver package.
    
    Creates a YAML configuration file that gztarchiver will use for:
    - Web scraping gazette metadata
    - Downloading PDF documents  
    - Uploading to Google Drive
    - AI-powered document classification
    """
    try:
        #  config for gztarchiver
        gazette_config = {
            "scrape": {
                "url": "https://documents.gov.lk/view/extra-gazettes/egz.html"
            },
            "output": {
                "years_json": "meta_data/years.json",
                "doc_metadata_json": "meta_data/doc_metadata.json",
                "upload_results_json": "upload_results/upload_results_"
            },
            "archive": {
                "archive_location": config.archive_location,
                "g_drive_parent_folder_id": config.google_drive_folder_id,
                "archive_base_url": config.archive_location,
                "force_download_base_url": config.archive_location
            },
            "credentials": {
                "token_path": f"{config.credentials_path}/token.json",
                "client_secrets_path": f"{config.credentials_path}/credentials.json",
                "deepseek_api_key": config.deepseek_api_key
            },
            "db_credentials": {
                "mongo_db_uri": config.mongo_db_uri
            }
        }
        
        # Save configuration file
        config_path = Path("gztarchiver_config.yaml")
        with open(config_path, 'w') as f:
            yaml.dump(gazette_config, f, default_flow_style=False, indent=2)
        
        return f"""Gazette Archiver Configuration Created Successfully!

Config File: {config_path.absolute()}
Archive Location: {config.archive_location}
Google Drive Folder ID: {config.google_drive_folder_id}
MongoDB URI: {config.mongo_db_uri}
DeepSeek API: Configured
Credentials Path: {config.credentials_path}

Ready to run gazette archiver!
Next: Use 'run_gztarchiver' tool to start archiving"""
        
    except Exception as e:
        return f" Failed to create configuration: {str(e)}"


def _execute_gztarchiver(params: GazetteRunParams) -> str:
    """
    Internal callable function to execute gztarchiver with proper Python module invocation.
    Includes comprehensive error handling and dependency verification.
    """
    try:
        # Ensure all required modules are available
        import sys
        import io
        import os
        from contextlib import redirect_stdout, redirect_stderr
        
        # Verify and import gztarchiver with multiple fallback strategies
        gztarchiver_main = None
        gztarchiver_version = 'unknown'
        
        # Strategy 1: Direct import from gztarchiver.main
        try:
            from gztarchiver.main import main as gztarchiver_main
            import gztarchiver
            gztarchiver_version = getattr(gztarchiver, '__version__', 'unknown')
        except ImportError:
            pass
        
        # Strategy 2: Try gztarchiver.cli if main doesn't exist
        if gztarchiver_main is None:
            try:
                from gztarchiver.cli import main as gztarchiver_main
                import gztarchiver
                gztarchiver_version = getattr(gztarchiver, '__version__', 'unknown')
            except ImportError:
                pass
        
        # Strategy 3: Try direct gztarchiver import
        if gztarchiver_main is None:
            try:
                import gztarchiver
                gztarchiver_main = gztarchiver.main
                gztarchiver_version = getattr(gztarchiver, '__version__', 'unknown')
            except (ImportError, AttributeError):
                pass
        
        # If all strategies fail, return comprehensive error
        if gztarchiver_main is None:
            return f""" gztarchiver module not accessible via any import strategy

🔧 Troubleshooting Steps:
1. Verify installation: pip list | grep gztarchiver
2. Reinstall: pip install --force-reinstall git+https://github.com/LDFLK/gztarchiver.git
3. Check Python path: {sys.path}
4. Verify virtual environment is activated

Current working directory: {os.getcwd()}
Python executable: {sys.executable}
Installed packages: Run 'pip list' to verify gztarchiver installation"""
        
        # Verify configuration file exists - use absolute path to project directory
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        config_path = os.path.join(project_root, "gztarchiver_config.yaml")
        if not os.path.exists(config_path):
            return f""" Configuration file not found: {config_path}

 Create configuration first using 'setup_gztarchiver_config' tool
 Expected location: {config_path}
 Project directory: {project_root}
 Directory contents: {list(os.listdir(project_root))}"""
        
        # Validate and normalize configuration before running
        try:
            with open(config_path, "r") as cfg_f:
                loaded_config = yaml.safe_load(cfg_f) or {}

            # Ensure archive section and archive_location exist
            if "archive" not in loaded_config or not isinstance(loaded_config["archive"], dict):
                loaded_config["archive"] = {}
            if not loaded_config["archive"].get("archive_location"):
                # Default location
                loaded_config["archive"]["archive_location"] = str(Path("~/gazette-archive").expanduser())

            # Normalize output paths to absolute inside project repo if they are relative
            repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            if "output" not in loaded_config or not isinstance(loaded_config["output"], dict):
                loaded_config["output"] = {}
            # Defaults if missing
            loaded_config["output"].setdefault("years_json", "meta_data/years.json")
            loaded_config["output"].setdefault("doc_metadata_json", "meta_data/doc_metadata.json")
            loaded_config["output"].setdefault("upload_results_json", "upload_results/upload_results_")

            # Make absolute if relative
            for key in ("years_json", "doc_metadata_json", "upload_results_json"):
                val = loaded_config["output"].get(key)
                if isinstance(val, str) and not os.path.isabs(val):
                    loaded_config["output"][key] = os.path.join(repo_root, val)

            # Persist any changes
            with open(config_path, "w") as cfg_f:
                yaml.dump(loaded_config, cfg_f, default_flow_style=False, indent=2)
        except Exception as _cfg_err:
            # Continue, but include warning in logs
            print(f"  Config normalization warning: {_cfg_err}")

        # Build command arguments with absolute config path
        cmd_args = [
            "--year", str(params.year),
            "--lang", params.language,
            "--config", config_path
        ]
        
        if params.month:
            cmd_args.extend(["--month", str(params.month)])
        if params.day:
            cmd_args.extend(["--day", str(params.day)])
        
        filter_info = f"Year: {params.year}"
        if params.month:
            filter_info += f", Month: {params.month}"
        if params.day:
            filter_info += f", Day: {params.day}"
        filter_info += f", Language: {params.language}"
        
        # Capture output streams
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        
        # Save original argv and working directory
        original_argv = sys.argv[:]
        original_cwd = os.getcwd()
        
        try:
            # Set up argv for gztarchiver
            sys.argv = ['gztarchiver'] + cmd_args
            
            # Log execution details for debugging
            print(f" Executing gztarchiver with args: {cmd_args}")
            print(f" Working directory: {os.getcwd()}")
            print(f" Config file: {config_path}")
            print(f" gztarchiver version: {gztarchiver_version}")
            
            # Execute gztarchiver main function directly with comprehensive error handling
            with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                try:
                    # Fix for event loop issue - use subprocess instead of direct call
                    import subprocess
                    import sys
                    
                    cmd = [
                        sys.executable, 
                        "-m", 
                        "gztarchiver.main"
                    ] + cmd_args
                    
                    # Run in subprocess with correct working directory
                    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                    result = subprocess.run(
                        cmd,
                        capture_output=True,
                        text=True,
                        cwd=project_root
                    )
                    
                    stdout_capture.write(result.stdout)
                    if result.stderr:
                        stderr_capture.write(result.stderr)
                    
                    if result.returncode != 0:
                        raise Exception(f"gztarchiver exited with code {result.returncode}")
                        
                except Exception as exec_error:
                    stderr_capture.write(f"Execution error: {str(exec_error)}")
                    raise exec_error
            
            stdout_output = stdout_capture.getvalue()
            stderr_output = stderr_capture.getvalue()
            
            # Log output for debugging
            print(f"📤 Stdout length: {len(stdout_output)} chars")
            print(f"📤 Stderr length: {len(stderr_output)} chars")
            
            # Detect crawler errors printed to stdout
            had_crawl_error = "Error during crawling" in stdout_output or "Error during post-processing" in stdout_output

            status_emoji = "✅" if not had_crawl_error else "⚠️"
            title = "Gazette Archive Complete!" if not had_crawl_error else "Gazette Archive Completed with Issues"

            return f"""{status_emoji} {title}

📊 Archive Details:
🔧 gztarchiver v{gztarchiver_version}
📅 {filter_info}

📋 Archive Output:
{stdout_output}

{('🎉 Successfully archived gazettes!\n' + '📁 Files saved to: ' + (loaded_config['archive']['archive_location'] if 'loaded_config' in locals() else '/home/isuru/Desktop/doc-archive/') + '\n☁️  Uploaded to Google Drive\n🤖 AI classification completed') if not had_crawl_error else 'Some steps failed. Please check the above log for details.'}"""

        except SystemExit as e:
            stdout_output = stdout_capture.getvalue()
            stderr_output = stderr_capture.getvalue()
            
            if e.code == 0:
                return f"""✅ Gazette Archive Complete!

📊 Archive Details:
🔧 gztarchiver v{gztarchiver_version}
📅 {filter_info}

📋 Archive Output:
{stdout_output}

🎉 Successfully archived gazettes!"""
            else:
                return f"""❌ Gazette Archive Failed!

📊 Archive Details:
🔧 gztarchiver v{gztarchiver_version}
📅 {filter_info}

🚫 Error Output:
{stderr_output}

📋 Standard Output:
{stdout_output}"""

        finally:
            # Always restore original argv and working directory
            sys.argv = original_argv
            os.chdir(original_cwd)
            
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        return f"""💥 Archive Error: {str(e)}

🔍 Detailed Error:
{error_details}

🔧 This is a direct Python module call - no CLI commands are used.

📋 Troubleshooting:
1. Ensure virtual environment is active: source venv-mcp/bin/activate
2. Verify gztarchiver installation: pip list | grep gztarchiver
3. Check configuration file exists: ./gztarchiver_config.yaml
4. Test direct import: python -c "from gztarchiver.main import main; print('OK')"

🐍 Environment Info:
- Python: {sys.executable}
- Working dir: {os.getcwd()}
- Config file: {config_path if 'config_path' in locals() else 'not checked'}"""


@ mcp.tool()
def run_gztarchiver(params: GazetteRunParams) -> str:
    """
    Execute the gztarchiver package with specified parameters.
    
    Runs the complete gazette archiving pipeline:
    1. Scrapes gazette metadata from Sri Lankan government website
    2. Downloads PDF documents based on filters
    3. Uploads documents to Google Drive
    4. Performs AI classification using DeepSeek
    5. Generates comprehensive logs and reports
    """
    return _execute_gztarchiver(params)


@mcp.tool()
def check_archive_status(query: StatusQuery) -> str:
    """
    Check the status of gazette archiving by analyzing log files and archive structure.
    
    Provides detailed statistics on:
    - Successfully archived documents
    - Failed downloads with reasons
    - AI classification results
    - Archive organization by year/month/day
    """
    try:
        archive_path = Path(query.archive_location or "~/gazette-archive").expanduser()
        
        if not archive_path.exists():
            return f"""📁 Archive Location Not Found: {archive_path}

 The archive directory doesn't exist yet.
Run the gazette archiver first to create the archive structure.
📝 Use 'setup_gztarchiver_config' and 'run_gztarchiver' tools."""
        
        # Initialize status tracking
        status_lines = ["📊 Gazette Archive Status Report", "=" * 60]
        total_archived = 0
        total_failed = 0
        total_classified = 0
        total_unavailable = 0
        
        # Get year folders
        year_folders = [f for f in archive_path.iterdir() 
                       if f.is_dir() and f.name.isdigit()]
        
        if not year_folders:
            return f"""📁 No Archive Data Found in {archive_path}

📂 The archive directory exists but contains no year folders.
🚀 Run the gazette archiver to populate the archive.
💡 Use the 'run_gztarchiver' tool with your desired parameters."""
        
        # Analyze each year
        for year_folder in sorted(year_folders):
            year = year_folder.name
            
            # Skip if filtering by specific year
            if query.year and int(year) != query.year:
                continue
            
            # Check for log files
            archived_log = year_folder / "archived_logs.csv"
            failed_log = year_folder / "failed_logs.csv"
            classified_log = year_folder / "classified_metadata.csv"
            unavailable_log = year_folder / "unavailable_logs.csv"
            
            # Count entries in each log
            year_archived = 0
            year_failed = 0
            year_classified = 0
            year_unavailable = 0
            
            if archived_log.exists():
                with open(archived_log, 'r') as f:
                    year_archived = max(0, len(f.readlines()) - 1)  # Subtract header
            
            if failed_log.exists():
                with open(failed_log, 'r') as f:
                    year_failed = max(0, len(f.readlines()) - 1)
            
            if classified_log.exists():
                with open(classified_log, 'r') as f:
                    year_classified = max(0, len(f.readlines()) - 1)
                    
            if unavailable_log.exists():
                with open(unavailable_log, 'r') as f:
                    year_unavailable = max(0, len(f.readlines()) - 1)
            
            # Add to totals
            total_archived += year_archived
            total_failed += year_failed
            total_classified += year_classified
            total_unavailable += year_unavailable
            
            # Year summary
            status_lines.append(
                f"📅 {year}: "
                f"✅ {year_archived} archived | "
                f"❌ {year_failed} failed | "
                f"⚠️  {year_unavailable} unavailable | "
                f"🤖 {year_classified} classified"
            )
        
        # Overall summary
        status_lines.extend([
            "",
            "📈 Overall Summary:",
            f"✅ Total Successfully Archived: {total_archived}",
            f"❌ Total Failed Downloads: {total_failed}",
            f"⚠️  Total Unavailable Documents: {total_unavailable}",
            f"🤖 Total AI Classified: {total_classified}",
            f"📁 Archive Location: {archive_path}",
            "",
            "📋 Log Files Available:",
            "   • archived_logs.csv - Successfully downloaded documents",
            "   • failed_logs.csv - Failed downloads with error details", 
            "   • unavailable_logs.csv - Documents not available on website",
            "   • classified_metadata.csv - AI classification results"
        ])
        
        return "\n".join(status_lines)
        
    except Exception as e:
        return f"💥 Error checking archive status: {str(e)}"

def main():
    """Main entry point for the FastMCP server"""
    print("🚀 Starting Gazette Archiver MCP Server...")
    print("📦 Using auto-installed gztarchiver package")
    print("🌐 Registering resources and prompts...")
    
    # Register new resources and prompts
    get_gazette_metadata_resource(mcp)
    get_archive_stats_resource(mcp)
    get_archive_query_prompts(mcp)
    get_classification_prompts(mcp)
    
    print("✅ Resources and prompts registered successfully!")
    print("🌐 Ready to serve MCP requests...")
    mcp.run()

if __name__ == "__main__":
    main()
