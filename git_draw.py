#!/usr/bin/env python3
import os
import subprocess
import json
import argparse
from datetime import datetime
from collections import defaultdict


def get_git_log(repo_path='.', branch=None, since=None, until=None):
    cmd = ['git', '-C', repo_path, 'log', '--format=%H|%an|%ae|%ad|%s', '--date=iso']
    
    if branch:
        cmd.append(branch)
    
    if since:
        cmd.append(f'--since={since}')
    
    if until:
        cmd.append(f'--until={until}')
    
    env = os.environ.copy()
    env['GIT_PAGER'] = ''
    env['LANG'] = 'zh_CN.UTF-8'
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
            encoding='utf-8',
            errors='replace',
            env=env
        )
        if result.stdout is None:
            return []
        
        lines = result.stdout.strip().split('\n')
        commits = []
        
        for line in lines:
            if not line:
                continue
            parts = line.split('|', 4)
            if len(parts) == 5:
                commits.append({
                    'hash': parts[0],
                    'author_name': parts[1],
                    'author_email': parts[2],
                    'date': parts[3],
                    'message': parts[4]
                })
        
        return commits
    except subprocess.CalledProcessError as e:
        error_msg = e.stderr.decode('utf-8', errors='replace') if e.stderr else str(e)
        print(f"Error getting git log: {error_msg}")
        return []
    except UnicodeDecodeError as e:
        print(f"Decode error: {e}")
        return []


def group_contributors(commits, by_contributor=True):
    if not by_contributor:
        return {commit['author_email']: commit['author_name'] for commit in commits}
    
    email_to_name = {}
    name_to_emails = defaultdict(set)
    
    for commit in commits:
        email = commit['author_email']
        name = commit['author_name']
        email_to_name[email] = name
        name_to_emails[name].add(email)
    
    contributors = []
    seen_emails = set()
    
    for name, emails in name_to_emails.items():
        contributor_commits = []
        for email in emails:
            if email in seen_emails:
                continue
            seen_emails.add(email)
            contributor_commits.extend([c for c in commits if c['author_email'] == email])
        contributors.append({
            'name': name,
            'emails': list(emails),
            'commit_count': len(contributor_commits)
        })
    
    return contributors


def calculate_time_distribution(commits, granularity='day'):
    distribution = defaultdict(int)
    
    for commit in commits:
        dt = datetime.fromisoformat(commit['date'].replace('Z', '+00:00'))
        
        if granularity == 'day':
            key = dt.strftime('%Y-%m-%d')
        elif granularity == 'week':
            key = f"{dt.year}-W{dt.isocalendar()[1]}"
        elif granularity == 'month':
            key = dt.strftime('%Y-%m')
        else:
            key = dt.strftime('%Y-%m-%d')
        
        distribution[key] += 1
    
    return sorted(distribution.items())


def analyze_commits(repo_path='.', branch=None, since=None, until=None, granularity='day', by_contributor=True):
    commits = get_git_log(repo_path, branch, since, until)
    
    if not commits:
        return {
            'total_commits': 0,
            'contributors': [],
            'time_distribution': [],
            'participants_count': 0
        }
    
    contributors = group_contributors(commits, by_contributor)
    time_dist = calculate_time_distribution(commits, granularity)
    
    total_commits = len(commits)
    
    for contributor in contributors:
        contributor['percentage'] = (contributor['commit_count'] / total_commits) * 100
    
    contributors.sort(key=lambda x: x['commit_count'], reverse=True)
    
    result = {
        'total_commits': total_commits,
        'participants_count': len(contributors),
        'time_range': {
            'since': since or 'beginning',
            'until': until or 'now'
        },
        'granularity': granularity,
        'branch': branch or 'all',
        'contributors': contributors,
        'time_distribution': [{'period': k, 'count': v} for k, v in time_dist]
    }
    
    return result


def main():
    parser = argparse.ArgumentParser(description='Git commit statistics tool')
    parser.add_argument('--repo', default='.', help='Path to git repository')
    parser.add_argument('--branch', help='Specific branch to analyze')
    parser.add_argument('--since', help='Start date (YYYY-MM-DD)')
    parser.add_argument('--until', help='End date (YYYY-MM-DD)')
    parser.add_argument('--granularity', choices=['day', 'week', 'month'], default='day',
                        help='Time granularity for distribution')
    parser.add_argument('--by-contributor', action='store_true', default=True,
                        help='Group commits by contributor (merge same name)')
    parser.add_argument('--by-email', action='store_true',
                        help='Group commits by email (do not merge)')
    
    args = parser.parse_args()
    
    result = analyze_commits(
        repo_path=args.repo,
        branch=args.branch,
        since=args.since,
        until=args.until,
        granularity=args.granularity,
        by_contributor=not args.by_email
    )
    
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()