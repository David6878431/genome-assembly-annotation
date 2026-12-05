#!/usr/bin/env perl
use strict;
use warnings;
use File::Temp qw(tempfile);
my ($program,$fasta,$training,@options)=@ARGV;
die "Usage: glimmhmm.pl binary fasta training options\n" unless $program && $fasta && $training && -x $program && -f $fasta && -d $training;
open my $in,'<',$fasta or die "open fasta: $!";
my ($id,$sequence)=('', '');
my $first=1;
sub predict_one {
 return unless length($id);
 my ($tmpfh,$name)=tempfile('glimmXXXXXX',SUFFIX=>'.fa',UNLINK=>1,DIR=>'.');
 print $tmpfh '>'.$id."\n".$sequence."\n";close $tmpfh or die "close temp: $!";
 print STDERR "Process $id\n";
 open my $pipe,'-|',$program,$name,$training,@options or die "exec GlimmerHMM: $!";
 while(my $line=<$pipe>){next if !$first && $line=~/^##gff-version/;print $line;}
 close $pipe or die "GlimmerHMM failed for $id: status=$?\n";
 unlink $name or die "unlink temp: $!";
 $first=0;print STDERR "Done $id\n";
}
while(my $line=<$in>){
 if($line=~/^>(\S+)/){my $next_id=$1;predict_one();$id=$next_id;$sequence='';}
 else{$line=~s/[\r\n]//g;$sequence.=$line;}
}
predict_one();close $in;
