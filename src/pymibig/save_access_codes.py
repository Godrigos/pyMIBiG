"""
Save target's BGCs access codes.
"""

import json
import sys
import tarfile
from itertools import islice

import pandas as pd
from rich.progress import track

from src.pymibig.console import console
from src.pymibig.constants import METADATA
from src.pymibig.treat_args import treat_args


def save_access_codes(args, basedir) -> list:
    '''
    Create a txt file listing BGCs codes

    Parameters
    ----------
    args : Args
        object of class Args containing user inputs
    basedir : str
        main module path
    '''
    df = pd.DataFrame(
        columns=['Code', 'Organism', 'Compounds', 'Biosynthetic Class',
                 'Completeness', 'Quality', 'Status']
        )

    archive = f'{basedir}/src/db/{METADATA}'

    try:
        with tarfile.open(archive) as tar:
            members = [m for m in tar.getmembers() if m.isfile()]

            for member in track(
                islice(members, 1, None),
                description='[bold green]Searching target access '
                            'codes...[/bold green]',
                total=max(len(members) - 1, 0),
            ):
                handle = tar.extractfile(member)
                if handle is None:
                    continue

                with handle:
                    data = json.load(handle)

                if treat_args(data, args):
                    row = {
                        'Code': data['accession'],
                        'Organism': data['taxonomy']['name'],
                        'Compounds': ', '.join(
                            c.get('name') for c in data['compounds']
                            ),
                        'Biosynthetic Class': ', '.join(
                            b.get('class')
                            for b in data['biosynthesis']['classes']
                            ),
                        'Completeness': data['completeness'],
                        'Quality': data['quality'],
                        'Status': data['status'],
                    }
                    df.loc[len(df)] = row

        if df.empty:
            console.print('[bold yellow]Your search had no '
                          'match[/bold yellow]')
            sys.exit(1)

        df.to_csv(
            f'{args.create_prefix}_codes.tsv', sep='\t', index=False
            )
        return df['Code'].to_list()

    except PermissionError:
        console.print(
            '[bold red]Permission to read directory or write '
            'file denied.[/bold red]'
            )
        sys.exit(1)
    except FileNotFoundError:
        console.print(f'[bold red]{archive} not found.[/bold red]')
        sys.exit(1)
