#!E:\perl\bin\perl.exe
##############################################################################
# Release : Luciano Salvoni
##############################################################################
use strict;
use lib qw(E:/Servidor/isa/modulos);


use Std::Config;
use Tango::Config;
use Cmp::Config;
use Ope::Config;
use Ope::Documento;
use utf8;
use File::Path;
use File::Copy;
use File::Basename;
use Time::HiRes qw(gettimeofday tv_interval sleep);

my $t0 = [gettimeofday];


my $conexionbd = Std::BD->conecto(); 

my $documentoaux 	= Ope::Documento->new($conexionbd->conexion());


my $moved_files = 0;

my @files = glob ("E:/Servidor/isa/public_html/imagenes/ar/*"); 
foreach my $file (@files) {
	

	my $filename = basename($file);

	my $ruta = $documentoaux->getImgRoute($filename, 1);
	##
	$ruta = 'E:/Servidor/isa/public_html/imagenes/ar2021/'.$ruta;
	
	if (!-e $ruta.$filename ){
		move($file, $ruta.$filename) or next;
		$moved_files ++;
		print $filename."------>".$ruta."<br>\n";
	}
	
}



print "Duration: ", tv_interval($t0), " seconds<br>\n";
print "Files Moved: ".$moved_files." <br>\n";



1;