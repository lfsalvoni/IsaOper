#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal - INTERFAZ UPDATE
# Release : Luciano Salvoni
##############################################################################
use strict;
use lib qw(G:/Servidor/isa/modulos);

use CGI;
use POSIX;
use Std::Config;
use File::Copy;
use Kks::Config;
use File::Basename;
 
my $filename; 
my @files = glob ($Kks::Config::csv_file. '/*.csv' ); 
foreach my $file (@files) {
	$filename = basename($file);
	my $file = $Kks::Config::csv_file.$filename;
	my $upload_file = $Kks::Config::upload_file.$filename;
	move($file, $upload_file) or die "No se pudo mover el archivo: ".$file." a : ".$upload_file." $!";

}


1;