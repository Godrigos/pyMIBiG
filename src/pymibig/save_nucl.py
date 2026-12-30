"""
Save the matched nucleotide sequences in FASTa format.
"""
import io
import sys
import tarfile
from itertools import islice

from Bio import SeqIO
from Bio.SeqRecord import SeqRecord
from rich.progress import track

from src.pymibig.console import console
from src.pymibig.constants import NUCLEOTIDE


def save_nucl(args, access_codes: list[str], basedir: str) -> None:
    '''
    Save the desired nucleotide sequences in a FASTA file. It has no return.

    Parameters:
    ----------
    args : Args
        object of class Args containing user inputs
    access_codes : list[str]
        codes list to retrieve from database
    basedir : str
        main module path
    '''
    desired_seqs: list[SeqRecord] = []

    try:
        with tarfile.open(f'{basedir}/src/db/{NUCLEOTIDE}') as tar:
            members = tar.getmembers()

            for member in track(
                islice(members, 1, None),
                description='[bold green]Saving nucleotide '
                            'sequences...[/bold green]',
                total=max(len(members) - 1, 0),
            ):
                handle = tar.extractfile(member)
                if handle is None:
                    continue

                with io.TextIOWrapper(handle) as text_handle:
                    seq = SeqIO.read(text_handle, 'genbank')

                if any(code in seq.id for code in access_codes):
                    desired_seqs.append(seq)

        SeqIO.write(
            desired_seqs,
            f'{args.create_prefix}_nucl.fasta', 'fasta')
    except PermissionError:
        console.print(
            '[bold red]Permission to read directory or write file '
            'denied.[/bold red]'
        )
        sys.exit()
