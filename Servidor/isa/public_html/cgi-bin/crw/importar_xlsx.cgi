#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal - MOVIMIENTOS BANCARIOS
# Release : Luciano Salvoni
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use POSIX;
use Std::Config;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Cmp::Config;
use Ope::Config;
use Ope::Operacion;
use Ope::Prestador;
use Ope::Certificado;
use Ope::Buque;
use Fin::MovimientoBancario;
use Fin::Config;
use Std::HTMLObject;
use Seg::ABM;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;
use Crw::Config;
use Crw::CrwOps;





my $conexionbd = Std::BD->conecto();


my $crw_off = Crw::CrwOps->new($conexionbd->conexion());


    use Spreadsheet::XLSX;

    my $FileName = "inmigration_new.xlsx";
	my $excel  = Spreadsheet::XLSX->new($FileName);
	
	foreach my $sheet (@{$excel -> {Worksheet}}) {
		
	   	my $col_check = $sheet -> {MinCol};
		
		my $x = 0;
		my $error_xls = "";
		my $min_row = $sheet -> {MinRow};
		my $mensaje_error = "";

		for (my $col_check; $col_check< $sheet -> {MaxCol}; $col_check++){
			
			my $cell = $sheet -> {Cells} [$min_row] [$col_check] ;
			$cell = $cell -> {Val}; 
			$cell =~ s/\s*$//; ##por si la columna del excell tiene algun espacio o caracter en blanco

			if ( $cell  ne $Crw::Config::crw_off{$x}){
				
				printf "archivo ".$cell."<br>";
				printf "config ".$Crw::Config::crw_off{$x}."<br>";

				$mensaje_error = "La estructura del archivo es incorrecta";
			}
			$x++;
			
			if ($mensaje_error){
				last;	
			} 
		}
        
		if (!$mensaje_error){
			
				my $row_data = $sheet -> {MinRow} + 1;

				foreach my $row ($row_data .. $sheet -> {MaxRow}) {
         
					$sheet -> {MaxCol} ||= $sheet -> {MinCol};
					
					my $x_cl = 0;
					
					foreach my $col ($sheet -> {MinCol} ..  $sheet -> {MaxCol}) {
                
						my $cell = $sheet -> {Cells} [$row] [$col];
		
						
                        my $value = $cell -> {Val};
						$value =~ s/\s*$//; ##por si la columna del excell tiene algun espacio o caracter en blanco
						
						$crw_off->setProperty($Crw::Config::crw_off{$x_cl}, 	$value );
						
						print $crw_off->getProperty($Crw::Config::crw_off{$x_cl})."<br>"; 
						
						$x_cl++
					}
							
				}

		}
			
		
		       printf("Sheet: %s\n", $sheet->{Name});
        
       $sheet -> {MaxRow} ||= $sheet -> {MinRow};
        
        foreach my $row ($sheet -> {MinRow} .. $sheet -> {MaxRow}) {
         
               $sheet -> {MaxCol} ||= $sheet -> {MinCol};
                
               foreach my $col ($sheet -> {MinCol} ..  $sheet -> {MaxCol}) {
                
                       my $cell = $sheet -> {Cells} [$row] [$col];
 
                       if ($row) {
                           printf("( %s , %s ) => %s<br>", $row, $col, $cell -> {Val});
                       }
 
               } 
 
       }
		
		
		
		
		
		
		
		
		}
	   
	   
	   
	   

 



1;