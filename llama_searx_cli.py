# llama_searx_cli.py
"""
Tiny Llama Searx CLI - Integrated search tool using Ollama and Searx
Automatically installs dependencies on first run
"""

import os
import sys
import subprocess
import json
import argparse
import requests
from typing import Optional, List, Dict, Any
from pathlib import Path

# Try importing required packages, install if missing
def ensure_dependencies():
    """Install required packages if not present"""
    required_packages = {
        'ollama': 'ollama',
        'requests': 'requests'
    }
    
    missing_packages = []
    for import_name, pip_name in required_packages.items():
        try:
            __import__(import_name)
        except ImportError:
            missing_packages.append(pip_name)
    
    if missing_packages:
        print(f"Installing missing dependencies: {', '.join(missing_packages)}")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--upgrade"] + missing_packages
        )
        print("Dependencies installed successfully!")

# Ensure dependencies before any imports
ensure_dependencies()

import ollama


class TinyLlamaSearcher:
    """Searx and Ollama integration for intelligent search"""
    
    def __init__(self, searx_url: str = "http://localhost:8888", model: str = "tinyllama"):
        """
        Initialize the searcher
        
        Args:
            searx_url: URL of the Searx instance
            model: Ollama model to use (default: tinyllama)
        """
        self.searx_url = searx_url.rstrip('/')
        self.model = model
        self.ollama_client = ollama.Client()
        self._verify_setup()
    
    def _verify_setup(self):
        """Verify Ollama is running and model exists"""
        try:
            # Check if Ollama is accessible
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            if response.status_code != 200:
                raise ConnectionError("Ollama API not responding correctly")
            
            models = response.json().get('models', [])
            model_names = [m['name'].split(':')[0] for m in models]
            
            if self.model not in model_names:
                print(f"Model '{self.model}' not found. Available models: {', '.join(model_names)}")
                print(f"Downloading {self.model}...")
                self.ollama_client.pull(self.model)
                print(f"Model {self.model} downloaded successfully!")
        
        except requests.exceptions.ConnectionError:
            print("\n❌ Error: Ollama is not running!")
            print("Please start Ollama with: ollama serve")
            sys.exit(1)
        except Exception as e:
            print(f"Warning: Setup verification failed: {e}")
    
    def search_searx(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search using Searx
        
        Args:
            query: Search query
            num_results: Number of results to retrieve
            
        Returns:
            List of search results
        """
        try:
            params = {
                'q': query,
                'format': 'json',
                'pageno': 1,
                'language': 'en-US'
            }
            
            response = requests.get(
                f"{self.searx_url}/search",
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                results = data.get('results', [])[:num_results]
                return results
            else:
                print(f"Warning: Searx returned status {response.status_code}")
                return []
        
        except requests.exceptions.ConnectionError:
            print("\n❌ Error: Cannot connect to Searx!")
            print(f"Please ensure Searx is running at {self.searx_url}")
            print("Or install Searx locally and run it")
            return []
        except Exception as e:
            print(f"Error searching Searx: {e}")
            return []
    
    def generate_summary(self, query: str, search_results: List[Dict]) -> str:
        """
        Generate a summary using Tiny Llama
        
        Args:
            query: Original search query
            search_results: Search results from Searx
            
        Returns:
            AI-generated summary
        """
        if not search_results:
            return "No search results to summarize."
        
        # Prepare search context
        context = "Search Results:\n"
        for i, result in enumerate(search_results, 1):
            title = result.get('title', 'No title')
            url = result.get('url', '')
            context += f"\n{i}. {title}\n   URL: {url}\n"
        
        prompt = f"""Based on these search results for "{query}", provide a brief, 
insightful summary:

{context}

Please provide a concise summary that synthesizes the key information from these results."""
        
        try:
            print("\n🤖 Generating summary with Tiny Llama...")
            response = self.ollama_client.generate(
                model=self.model,
                prompt=prompt,
                stream=False,
                options={
                    'temperature': 0.7,
                    'top_p': 0.9,
                    'top_k': 40
                }
            )
            
            return response.get('response', 'Failed to generate summary')
        
        except Exception as e:
            print(f"Error generating summary: {e}")
            return "Summary generation failed"
    
    def answer_question(self, query: str, search_results: List[Dict]) -> str:
        """
        Generate an answer to a question using search results
        
        Args:
            query: Question to answer
            search_results: Search results from Searx
            
        Returns:
            AI-generated answer
        """
        if not search_results:
            return "No search results available to answer the question."
        
        # Prepare search context
        context = "Relevant Information:\n"
        for i, result in enumerate(search_results, 1):
            title = result.get('title', 'No title')
            context += f"{i}. {title}\n"
        
        prompt = f"""Based on this information, answer the following question:

Question: {query}

{context}

Provide a clear, concise answer based on the information above."""
        
        try:
            print("\n🤖 Generating answer with Tiny Llama...")
            response = self.ollama_client.generate(
                model=self.model,
                prompt=prompt,
                stream=False,
                options={
                    'temperature': 0.3,
                    'top_p': 0.9,
                    'top_k': 40
                }
            )
            
            return response.get('response', 'Failed to generate answer')
        
        except Exception as e:
            print(f"Error generating answer: {e}")
            return "Answer generation failed"
    
    def search_and_summarize(self, query: str, num_results: int = 5) -> Dict[str, Any]:
        """
        Perform search and generate summary in one step
        
        Args:
            query: Search query
            num_results: Number of results to use
            
        Returns:
            Dictionary with results and summary
        """
        print(f"\n🔍 Searching for: {query}")
        results = self.search_searx(query, num_results)
        
        if not results:
            return {
                'query': query,
                'results': [],
                'summary': 'No results found'
            }
        
        print(f"✅ Found {len(results)} results")
        
        summary = self.generate_summary(query, results)
        
        return {
            'query': query,
            'results': results,
            'summary': summary
        }
    
    def search_and_answer(self, query: str, num_results: int = 5) -> Dict[str, Any]:
        """
        Perform search and generate answer in one step
        
        Args:
            query: Question to answer
            num_results: Number of results to use
            
        Returns:
            Dictionary with results and answer
        """
        print(f"\n❓ Answering: {query}")
        results = self.search_searx(query, num_results)
        
        if not results:
            return {
                'query': query,
                'results': [],
                'answer': 'No results found'
            }
        
        print(f"✅ Found {len(results)} results")
        
        answer = self.answer_question(query, results)
        
        return {
            'query': query,
            'results': results,
            'answer': answer
        }


def display_results(data: Dict[str, Any], show_results: bool = True):
    """Display search results and AI output"""
    print("\n" + "="*70)
    print(f"Query: {data['query']}")
    print("="*70)
    
    if show_results and data.get('results'):
        print("\n📌 Search Results:")
        for i, result in enumerate(data['results'], 1):
            print(f"\n{i}. {result.get('title', 'No title')}")
            print(f"   URL: {result.get('url', 'N/A')}")
    
    if 'summary' in data:
        print(f"\n📝 Summary:\n{data['summary']}")
    
    if 'answer' in data:
        print(f"\n💡 Answer:\n{data['answer']}")
    
    print("\n" + "="*70)


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Tiny Llama Searx CLI - Intelligent search with local LLM",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  llama-search "What is climate change?" --answer
  llama-search "Python programming tips" --summarize
  llama-search "latest AI news" --results 10
        """
    )
    
    parser.add_argument(
        'query',
        help='Search query or question'
    )
    
    parser.add_argument(
        '--answer',
        action='store_true',
        help='Generate an answer to the query'
    )
    
    parser.add_argument(
        '--summarize',
        action='store_true',
        help='Generate a summary of search results'
    )
    
    parser.add_argument(
        '--results',
        type=int,
        default=5,
        help='Number of search results to use (default: 5)'
    )
    
    parser.add_argument(
        '--searx-url',
        default='http://localhost:8888',
        help='URL of Searx instance (default: http://localhost:8888)'
    )
    
    parser.add_argument(
        '--model',
        default='tinyllama',
        help='Ollama model to use (default: tinyllama)'
    )
    
    parser.add_argument(
        '--json',
        action='store_true',
        help='Output as JSON'
    )
    
    args = parser.parse_args()
    
    # Ensure dependencies are installed
    ensure_dependencies()
    
    # Initialize searcher
    searcher = TinyLlamaSearcher(
        searx_url=args.searx_url,
        model=args.model
    )
    
    # Perform search
    if args.answer:
        result = searcher.search_and_answer(args.query, args.results)
    elif args.summarize:
        result = searcher.search_and_summarize(args.query, args.results)
    else:
        # Default: just search
        print(f"\n🔍 Searching for: {args.query}")
        results = searcher.search_searx(args.query, args.results)
        result = {'query': args.query, 'results': results}
    
    # Output results
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        show_results = not (args.answer or args.summarize)
        display_results(result, show_results=show_results)


if __name__ == '__main__':
    main()
