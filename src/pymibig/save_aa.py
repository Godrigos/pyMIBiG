"""
Save the matched amino acid sequences in FASTa format.
"""

import gzip
import sys

from Bio import SeqIO
from rich.progress import track

from src.pymibig.console import console
from src.pymibig.constants import AA


def save_aa(args, access_codes: list[str], basedir: str) -> None:
    '''
    Save the desired amino acid sequences in a FASTa file.

    Parameters:
    ----------
    args : Args
        object of class Args containing user inputs
    basedir : str
        main module path
    '''
    desired_seqs: list = []

    try:
        with gzip.open(f'{basedir}/src/db/{AA}', mode='rt') as gz:
            total = len(list(SeqIO.parse(gz, 'fasta')))

        with gzip.open(f'{basedir}/src/db/{AA}', mode='rt') as gz:
            for seq in track(SeqIO.parse(gz, 'fasta'),
            description='[bold green]Saving amino acid '
                        'sequences...[/bold green]',
            total=total):
                if any(code in seq.id for code in access_codes):
                    desired_seqs.append(seq)

        SeqIO.write(
            desired_seqs,
            f'{args.create_prefix}_aa.fasta', 'fasta')
    except PermissionError:
        console.print(
            '[bold red]Permission to read directory or write file '
            'denied.[/bold red]'
            )
        sys.exit()
